import { Loader2 } from "lucide-react";

export function LoadingState() {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-stone-200 bg-white p-10 text-center">
      <Loader2 className="h-8 w-8 animate-spin text-emerald-700" />
      <p className="mt-3 text-sm font-semibold text-stone-800">
        Validating image quality and running leaf screening...
      </p>
      <p className="mt-1 text-xs text-stone-500">
        Checking clarity, brightness, and supported Tomato, Potato, and Bell Pepper patterns.
      </p>
    </div>
  );
}
