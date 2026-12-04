import { AlertTriangle, Camera } from "lucide-react";

interface QualityWarningProps {
  title: string;
  message: string;
  tips?: string[];
  kvkUrl?: string;
}

export function QualityWarning({ title, message, tips, kvkUrl }: QualityWarningProps) {
  return (
    <div className="rounded-xl border border-amber-300 bg-amber-50 p-5 text-amber-950">
      <div className="flex items-start gap-3">
        <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
        <div className="space-y-2">
          <h3 className="text-base font-semibold">{title}</h3>
          <p className="text-sm leading-relaxed">{message}</p>
          {tips && tips.length > 0 && (
            <div className="pt-1">
              <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-amber-800">
                <Camera className="h-3.5 w-3.5" />
                How to improve your photo
              </p>
              <ul className="mt-1 list-disc space-y-1 pl-5 text-sm">
                {tips.map((tip) => (
                  <li key={tip}>{tip}</li>
                ))}
              </ul>
            </div>
          )}
          {kvkUrl && (
            <p className="pt-1 text-sm">
              Need verified agronomic help?{" "}
              <a
                href={kvkUrl}
                target="_blank"
                rel="noreferrer"
                className="font-semibold underline hover:text-amber-800"
              >
                Find your nearest Krishi Vigyan Kendra (KVK)
              </a>
              .
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
