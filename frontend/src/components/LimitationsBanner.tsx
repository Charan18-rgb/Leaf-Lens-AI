import { Info } from "lucide-react";

export function LimitationsBanner() {
  return (
    <div className="rounded-xl border border-stone-200 bg-stone-100 p-4 text-xs text-stone-700 space-y-1.5">
      <p className="flex items-center gap-1.5 font-semibold text-stone-800">
        <Info className="h-4 w-4 text-stone-600" />
        Screening Limitations &amp; Expert Referral
      </p>
      <p>
        LeafLens AI evaluates only 15 supported categories across Tomato, Potato, and Bell Pepper. Visually similar conditions, early asymptomatic stages, or field photos differing from training data may reduce reliability.
      </p>
      <p>
        Always consult your local{" "}
        <a
          href="https://kvk.icar.gov.in/"
          target="_blank"
          rel="noreferrer"
          className="font-semibold text-emerald-800 underline"
        >
          Krishi Vigyan Kendra (KVK)
        </a>{" "}
        or certified agronomist before applying chemical treatments or pesticides.
      </p>
    </div>
  );
}
