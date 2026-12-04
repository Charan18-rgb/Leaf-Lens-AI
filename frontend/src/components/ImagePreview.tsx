import { RefreshCw } from "lucide-react";

interface ImagePreviewProps {
  previewUrl: string;
  fileName: string;
  onReplace: () => void;
  disabled?: boolean;
}

export function ImagePreview({ previewUrl, fileName, onReplace, disabled }: ImagePreviewProps) {
  return (
    <div className="rounded-xl border border-stone-200 bg-white p-4 shadow-xs">
      <div className="mb-3 flex items-center justify-between gap-2">
        <span className="truncate text-sm font-medium text-stone-700">{fileName}</span>
        <button
          type="button"
          onClick={onReplace}
          disabled={disabled}
          className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 px-3 py-1.5 text-xs font-medium text-stone-700 hover:bg-stone-100 disabled:opacity-50"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          Replace Image
        </button>
      </div>
      <div className="flex justify-center overflow-hidden rounded-lg bg-stone-100">
        <img
          src={previewUrl}
          alt="Uploaded plant leaf preview"
          className="max-h-80 w-auto object-contain"
        />
      </div>
    </div>
  );
}
