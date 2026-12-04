import { AlertCircle, Bug, CheckCircle2, Sprout } from "lucide-react";
import type { AnalyzeSuccessResponse } from "../services/api";
import { ConfidenceIndicator } from "./ConfidenceIndicator";

interface PredictionResultProps {
  result: AnalyzeSuccessResponse;
}

export function PredictionResult({ result }: PredictionResultProps) {
  const isHealthy = result.is_healthy;
  const isPest = result.condition_type === "pest";

  return (
    <div className="rounded-xl border border-stone-200 bg-white p-6 shadow-xs">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-stone-100 px-3 py-1 text-xs font-semibold text-stone-700">
            <Sprout className="h-3.5 w-3.5 text-emerald-700" />
            Preliminary AI Screening Prediction — Not a Confirmed Diagnosis
          </span>
          <h2 className="mt-3 text-2xl font-bold text-stone-900">
            {result.crop}: {result.condition_name}
          </h2>
        </div>

        <span
          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-semibold ${
            isHealthy
              ? "bg-emerald-100 text-emerald-900"
              : isPest
              ? "bg-orange-100 text-orange-900"
              : "bg-rose-100 text-rose-900"
          }`}
        >
          {isHealthy ? (
            <CheckCircle2 className="h-4 w-4" />
          ) : isPest ? (
            <Bug className="h-4 w-4" />
          ) : (
            <AlertCircle className="h-4 w-4" />
          )}
          {isHealthy
            ? "No Supported Disease Detected"
            : isPest
            ? "Pest-Related Condition"
            : "Potential Disease Pattern"}
        </span>
      </div>

      <p className="mt-3 rounded-lg bg-stone-100 px-3.5 py-2.5 text-sm text-stone-700">
        {result.disclaimer}
      </p>

      {result.crop_mismatch_warning && result.crop_mismatch_message && (
        <div className="mt-3 rounded-lg border border-amber-300 bg-amber-50 px-3.5 py-2.5 text-sm text-amber-950">
          <strong>Crop Verification Notice:</strong> {result.crop_mismatch_message}
        </div>
      )}

      <div className="mt-4">
        <ConfidenceIndicator confidence={result.confidence} />
      </div>
    </div>
  );
}
