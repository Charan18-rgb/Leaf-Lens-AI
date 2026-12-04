import { BookOpen, ExternalLink, ShieldCheck } from "lucide-react";
import type { AnalyzeSuccessResponse } from "../services/api";

export function DiseaseInfo({
  description,
  symptoms,
}: {
  description?: string;
  symptoms: string[];
}) {
  return (
    <div className="rounded-xl border border-stone-200 bg-white p-5 space-y-3">
      <h3 className="flex items-center gap-2 text-base font-semibold text-stone-900">
        <BookOpen className="h-4 w-4 text-emerald-700" />
        Condition Overview &amp; Visible Symptoms
      </h3>
      {description && (
        <p className="text-sm text-stone-700 leading-relaxed">{description}</p>
      )}
      <ul className="list-disc space-y-1.5 pl-5 text-sm text-stone-700">
        {symptoms.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

export function GuidanceDisplay({ result }: { result: AnalyzeSuccessResponse }) {
  return (
    <div className="rounded-xl border border-stone-200 bg-white p-5 space-y-4">
      <div>
        <h3 className="flex items-center gap-2 text-base font-semibold text-stone-900">
          <ShieldCheck className="h-4 w-4 text-emerald-700" />
          Preventive Agricultural Guidance
        </h3>
        <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-stone-700">
          {result.preventive_measures.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ul>
      </div>

      <div className="border-t border-stone-200 pt-3 text-xs text-stone-600 space-y-1">
        <p>
          <strong>Source:</strong> {result.source_institution} — {result.source_title}
        </p>
        <p>
          <strong>Scope Note:</strong> {result.applicability_note}
        </p>
        <a
          href={result.source_url}
          target="_blank"
          rel="noreferrer"
          className="inline-flex items-center gap-1 font-semibold text-emerald-700 hover:underline"
        >
          View Official Reference
          <ExternalLink className="h-3.5 w-3.5" />
        </a>
      </div>
    </div>
  );
}
