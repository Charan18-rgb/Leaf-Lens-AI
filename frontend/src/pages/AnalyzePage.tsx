import { useEffect, useState } from "react";
import { Microscope } from "lucide-react";
import { CropSelector } from "../components/CropSelector";
import { ImagePreview } from "../components/ImagePreview";
import { LoadingState } from "../components/LoadingState";
import { UploadZone } from "../components/UploadZone";
import { analyzeLeafImage, type AnalyzeResponse } from "../services/api";

interface AnalyzePageProps {
  onResultReady: (result: AnalyzeResponse, previewUrl: string) => void;
}

export function AnalyzePage({ onResultReady }: AnalyzePageProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string>("");
  const [cropHint, setCropHint] = useState<string>("Not specified");
  const [includeGradcam, setIncludeGradcam] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string>("");
  const [isLoading, setIsLoading] = useState<boolean>(false);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  function handleFileSelected(file: File) {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    const url = URL.createObjectURL(file);
    setSelectedFile(file);
    setPreviewUrl(url);
    setErrorMsg("");
  }

  function handleReplace() {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(null);
    setPreviewUrl("");
    setErrorMsg("");
  }

  async function handleSubmit() {
    if (!selectedFile) return;
    setIsLoading(true);
    setErrorMsg("");
    try {
      const result = await analyzeLeafImage(selectedFile, cropHint, includeGradcam);
      onResultReady(result, previewUrl);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to analyze image.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-stone-900">Analyze Plant Leaf</h1>
        <p className="mt-1 text-sm text-stone-600">
          Upload a clear photograph of a single Tomato, Potato, or Bell Pepper leaf.
        </p>
      </div>

      {errorMsg && (
        <div className="rounded-lg border border-rose-300 bg-rose-50 px-4 py-3 text-sm text-rose-900">
          {errorMsg}
        </div>
      )}

      {!selectedFile ? (
        <UploadZone onFileSelected={handleFileSelected} onValidationError={setErrorMsg} />
      ) : (
        <ImagePreview
          previewUrl={previewUrl}
          fileName={selectedFile.name}
          onReplace={handleReplace}
          disabled={isLoading}
        />
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <CropSelector value={cropHint} onChange={setCropHint} disabled={isLoading} />
        <div className="rounded-xl border border-stone-200 bg-white p-4 flex flex-col justify-between">
          <div>
            <p className="text-sm font-semibold text-stone-800">Optional Visual Explanation</p>
            <p className="mt-0.5 text-xs text-stone-500">
              Generate a Grad-CAM activation overlay highlighting influential image regions.
            </p>
          </div>
          <label className="mt-3 inline-flex items-center gap-2 text-sm text-stone-700 cursor-pointer">
            <input
              type="checkbox"
              checked={includeGradcam}
              onChange={(e) => setIncludeGradcam(e.target.checked)}
              disabled={isLoading}
              className="h-4 w-4 rounded border-stone-300 text-emerald-700 focus:ring-emerald-600"
            />
            Include Grad-CAM overlay (optional)
          </label>
        </div>
      </div>

      {isLoading ? (
        <LoadingState />
      ) : (
        <button
          type="button"
          onClick={handleSubmit}
          disabled={!selectedFile}
          className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-700 px-5 py-3 text-sm font-semibold text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:bg-stone-300"
        >
          <Microscope className="h-4 w-4" />
          Run Preliminary Leaf Screening
        </button>
      )}
    </div>
  );
}
