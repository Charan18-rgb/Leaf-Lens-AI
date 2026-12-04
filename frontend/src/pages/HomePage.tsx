import { ArrowRight, CheckCircle, ShieldAlert, Sprout } from "lucide-react";

interface HomePageProps {
  onStartAnalyze: () => void;
  onGoAbout: () => void;
}

export function HomePage({ onStartAnalyze, onGoAbout }: HomePageProps) {
  return (
    <div className="space-y-8">
      <section className="rounded-2xl border border-stone-200 bg-white p-8 shadow-xs">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-900">
          <Sprout className="h-3.5 w-3.5" />
          HACKKSHETRA 3.0 · Offline-First Precision Agriculture
        </span>
        <h1 className="mt-4 text-3xl font-bold tracking-tight text-stone-900 sm:text-4xl">
          LeafLens AI – Plant Disease &amp; Pest-Related Condition Screening
        </h1>
        <p className="mt-3 max-w-2xl text-base text-stone-600 leading-relaxed">
          Upload a leaf photograph of Tomato, Potato, or Bell Pepper for preliminary visual screening, automated image-quality validation, and preventive agricultural guidance backed by Indian extension institutions.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <button
            type="button"
            onClick={onStartAnalyze}
            className="inline-flex items-center gap-2 rounded-lg bg-emerald-700 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800"
          >
            Start Leaf Screening
            <ArrowRight className="h-4 w-4" />
          </button>
          <button
            type="button"
            onClick={onGoAbout}
            className="rounded-lg border border-stone-300 bg-white px-5 py-2.5 text-sm font-semibold text-stone-700 hover:bg-stone-50"
          >
            Scope &amp; Limitations
          </button>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-stone-200 bg-white p-5">
          <CheckCircle className="h-6 w-6 text-emerald-700" />
          <h2 className="mt-3 text-base font-semibold text-stone-900">Quality Gatekeeping</h2>
          <p className="mt-1 text-sm text-stone-600">
            Blurry, dark, overexposed, or low-resolution photos are flagged before running inference.
          </p>
        </div>
        <div className="rounded-xl border border-stone-200 bg-white p-5">
          <ShieldAlert className="h-6 w-6 text-amber-600" />
          <h2 className="mt-3 text-base font-semibold text-stone-900">Honest Uncertainty</h2>
          <p className="mt-1 text-sm text-stone-600">
            Low-confidence results are never forced into a diagnosis and instead direct you to a local KVK expert.
          </p>
        </div>
        <div className="rounded-xl border border-stone-200 bg-white p-5">
          <Sprout className="h-6 w-6 text-emerald-700" />
          <h2 className="mt-3 text-base font-semibold text-stone-900">Traceable Guidance</h2>
          <p className="mt-1 text-sm text-stone-600">
            Preventive steps reference TNAU Agritech, ICAR-IIHR, ICAR-CPRI, and ICAR KVK without fabricated chemical dosages.
          </p>
        </div>
      </section>
    </div>
  );
}
