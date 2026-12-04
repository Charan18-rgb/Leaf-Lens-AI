import { ArrowLeft } from "lucide-react";
import { GradCamViewer } from "../components/GradCamViewer";
import { DiseaseInfo, GuidanceDisplay } from "../components/GuidanceDisplay";
import { LimitationsBanner } from "../components/LimitationsBanner";
import { PredictionResult } from "../components/PredictionResult";
import { QualityWarning } from "../components/QualityWarning";
import type { AnalyzeResponse } from "../services/api";

interface ResultsPageProps {
  result: AnalyzeResponse | null;
  previewUrl: string;
  onAnalyzeAnother: () => void;
}

export function ResultsPage({ result, previewUrl, onAnalyzeAnother }: ResultsPageProps) {
  if (!result) {
    return (
      <div className="rounded-xl border border-stone-200 bg-white p-8 text-center">
        <p className="text-sm text-stone-600">No screening result yet. Upload a leaf image to begin.</p>
        <button
          type="button"
          onClick={onAnalyzeAnother}
          className="mt-4 rounded-lg bg-emerald-700 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-800"
        >
          Go to Analyze
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-stone-900">Screening Results</h1>
        <button
          type="button"
          onClick={onAnalyzeAnother}
          className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-sm font-medium text-stone-700 hover:bg-stone-50"
        >
          <ArrowLeft className="h-4 w-4" />
          Analyze Another Image
        </button>
      </div>

      {result.status === "rejected_quality" && (
        <QualityWarning
          title="Image Quality Check Failed — Please Retake Photo"
          message={result.message}
          tips={result.retake_tips}
        />
      )}

      {result.status === "low_confidence" && (
        <QualityWarning
          title="Low-Confidence Screening — Expert Consultation Recommended"
          message={result.message}
          tips={[
            "Ensure the leaf fills most of the frame in natural daylight",
            "Verify the crop is Tomato, Potato, or Bell Pepper",
          ]}
          kvkUrl={result.kvk_url}
        />
      )}

      {result.status === "success" && (
        <>
          <PredictionResult result={result} />
          <div className="grid gap-4 md:grid-cols-2">
            <DiseaseInfo description={result.description} symptoms={result.symptoms} />
            <GuidanceDisplay result={result} />
          </div>
          {previewUrl && (
            <GradCamViewer
              originalUrl={previewUrl}
              heatmapBase64={result.gradcam_heatmap_base64}
              gradcamBase64={result.gradcam_base64}
            />
          )}
        </>
      )}

      <LimitationsBanner />
    </div>
  );
}
