interface ConfidenceIndicatorProps {
  confidence: number;
}

export function ConfidenceIndicator({ confidence }: ConfidenceIndicatorProps) {
  const pct = Math.round(confidence * 100);
  const tier =
    confidence >= 0.85
      ? { label: "High Model Certainty", color: "bg-emerald-600", badge: "bg-emerald-100 text-emerald-900" }
      : { label: "Moderate Model Certainty", color: "bg-amber-500", badge: "bg-amber-100 text-amber-900" };

  return (
    <div className="space-y-2 rounded-lg border border-stone-200 bg-stone-50 p-3.5">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-semibold uppercase tracking-wide text-stone-600">
          Model Confidence Score
        </span>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${tier.badge}`}>
          {pct}% · {tier.label}
        </span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-stone-200">
        <div className={`h-full ${tier.color}`} style={{ width: `${pct}%` }} />
      </div>
      <p className="text-xs text-stone-500">
        A model confidence score reflects statistical similarity to training images and is not proof that a prediction is correct.
      </p>
    </div>
  );
}
