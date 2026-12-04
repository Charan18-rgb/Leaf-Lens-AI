"""Model training script supporting Path A (MobileNetV2/V3) and Path B (Custom CNN)."""

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Subset, WeightedRandomSampler
from torchvision import datasets, transforms

BACKEND_ROOT = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.ml_inference import build_model  # noqa: E402
from app.services.preprocessing import IMAGENET_MEAN, IMAGENET_STD  # noqa: E402


def build_loaders(
    data_dir: Path,
    image_size: int,
    batch_size: int,
    imbalance_strategy: str = "loss_weight",
    pilot: bool = False,
) -> tuple[DataLoader, DataLoader, list[str], dict[str, int], torch.Tensor | None]:
    """Build train/val DataLoaders without combining aggressive sampling + loss weighting."""
    train_tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    eval_tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )

    train_ds = datasets.ImageFolder(data_dir / "train", transform=train_tf)
    val_ds = datasets.ImageFolder(data_dir / "val", transform=eval_tf)
    class_names = train_ds.classes
    class_to_idx = train_ds.class_to_idx

    targets = train_ds.targets
    counts = Counter(targets)
    num_classes = len(class_names)
    total = len(targets)

    loss_weights: torch.Tensor | None = None
    if imbalance_strategy == "loss_weight":
        loss_weights = torch.tensor(
            [total / (num_classes * max(1, counts[i])) for i in range(num_classes)],
            dtype=torch.float32,
        )

    if pilot:
        rng = np.random.default_rng(42)
        tr_idx = rng.choice(len(train_ds), size=max(32, len(train_ds) // 10), replace=False)
        va_idx = rng.choice(len(val_ds), size=max(16, len(val_ds) // 10), replace=False)
        train_loader = DataLoader(Subset(train_ds, tr_idx.tolist()), batch_size=batch_size, shuffle=True, num_workers=0)
        val_loader = DataLoader(Subset(val_ds, va_idx.tolist()), batch_size=batch_size, shuffle=False, num_workers=0)
        return train_loader, val_loader, class_names, class_to_idx, loss_weights

    if imbalance_strategy == "sampler":
        sample_weights = [1.0 / max(1, counts[t]) for t in targets]
        sampler = WeightedRandomSampler(sample_weights, num_samples=len(sample_weights), replacement=True)
        train_loader = DataLoader(train_ds, batch_size=batch_size, sampler=sampler, num_workers=2, pin_memory=True)
    else:
        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=2, pin_memory=True)

    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=2, pin_memory=True)
    return train_loader, val_loader, class_names, class_to_idx, loss_weights


def train(args: argparse.Namespace) -> None:
    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    print(
        f"Training device={device}, arch={args.arch}, pretrained={args.pretrained}, "
        f"imbalance={args.imbalance_strategy}, pilot={args.pilot}"
    )

    train_loader, val_loader, class_names, class_to_idx, class_weights = build_loaders(
        args.data_dir,
        args.image_size,
        args.batch_size,
        imbalance_strategy=args.imbalance_strategy,
        pilot=args.pilot,
    )

    model = build_model(args.arch, num_classes=len(class_names), pretrained=args.pretrained).to(device)
    if args.pretrained and args.freeze_backbone and hasattr(model, "features"):
        for param in model.features.parameters():
            param.requires_grad = False

    criterion = nn.CrossEntropyLoss(
        weight=class_weights.to(device) if class_weights is not None else None
    )
    optimizer = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()), lr=args.lr, weight_decay=1e-4
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, args.epochs))

    best_val_acc = -1.0
    history: list[dict[str, float]] = []

    for epoch in range(1, args.epochs + 1):
        # Optional progressive unfreezing of last feature blocks after warmup
        if (
            args.pretrained
            and args.freeze_backbone
            and args.unfreeze_epoch > 0
            and epoch == args.unfreeze_epoch
            and hasattr(model, "features")
        ):
            print(f"Unfreezing final feature layers at epoch {epoch} with lr={args.lr * 0.1:.1e}")
            for param in model.features[-4:].parameters():
                param.requires_grad = True
            optimizer = torch.optim.AdamW(
                filter(lambda p: p.requires_grad, model.parameters()),
                lr=args.lr * 0.1,
                weight_decay=1e-4,
            )
            scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
                optimizer, T_max=max(1, args.epochs - epoch + 1)
            )

        if device.type == "cuda":
            torch.cuda.reset_peak_memory_stats(device)

        t0 = time.perf_counter()
        model.train()
        running_loss = 0.0
        for x, y in train_loader:
            x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()
            running_loss += float(loss.item()) * x.size(0)

        scheduler.step()
        train_loss = running_loss / max(1, len(train_loader.dataset))

        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for x, y in val_loader:
                x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
                preds = model(x).argmax(dim=1)
                correct += int((preds == y).sum().item())
                total += int(y.size(0))

        val_acc = correct / max(1, total)
        elapsed = time.perf_counter() - t0
        peak_vram_mb = (
            round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1)
            if device.type == "cuda"
            else 0.0
        )
        print(
            f"Epoch {epoch}/{args.epochs} - loss={train_loss:.4f} - val_acc={val_acc:.4f} "
            f"- time={elapsed:.1f}s - peak_vram={peak_vram_mb}MB"
        )
        history.append(
            {
                "epoch": epoch,
                "train_loss": round(train_loss, 4),
                "val_acc": round(val_acc, 4),
                "seconds": round(elapsed, 2),
                "peak_vram_mb": peak_vram_mb,
            }
        )

        if val_acc > best_val_acc and not args.pilot:
            best_val_acc = val_acc
            args.out_model.parent.mkdir(parents=True, exist_ok=True)
            torch.save(
                {
                    "architecture": args.arch,
                    "class_names": class_names,
                    "class_to_idx": class_to_idx,
                    "image_size": args.image_size,
                    "normalization": {"mean": list(IMAGENET_MEAN), "std": list(IMAGENET_STD)},
                    "config": {
                        "pretrained": args.pretrained,
                        "freeze_backbone": args.freeze_backbone,
                        "unfreeze_epoch": args.unfreeze_epoch,
                        "imbalance_strategy": args.imbalance_strategy,
                        "epochs": args.epochs,
                        "best_val_acc": round(best_val_acc, 4),
                    },
                    "state_dict": model.state_dict(),
                },
                args.out_model,
            )

    if not args.pilot:
        log_path = args.out_model.with_suffix(".history.json")
        log_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
        print(f"Saved best checkpoint (val_acc={best_val_acc:.4f}) to {args.out_model}")
    else:
        pilot_path = Path("ml/pilot_benchmark.json")
        pilot_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
        print(f"Pilot benchmark saved to {pilot_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train LeafLens AI classification model.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/plantvillage"))
    parser.add_argument("--out-model", type=Path, default=Path("backend/models/leaflens_model.pth"))
    parser.add_argument("--arch", choices=["mobilenet_v2", "mobilenet_v3_small", "custom_cnn"], default="mobilenet_v2")
    parser.add_argument("--pretrained", action="store_true", help="Path A: use ImageNet pretrained weights")
    parser.add_argument("--freeze-backbone", action="store_true", help="Freeze feature extractor initially")
    parser.add_argument("--unfreeze-epoch", type=int, default=4, help="Epoch to unfreeze final blocks (0=never)")
    parser.add_argument("--imbalance-strategy", choices=["none", "loss_weight", "sampler"], default="loss_weight")
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--pilot", action="store_true", help="H3 10%-subset 2-epoch benchmark")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()
    train(args)


if __name__ == "__main__":
    main()
