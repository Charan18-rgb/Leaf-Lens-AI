interface GradCamViewerProps {
  originalUrl: string;
  heatmapBase64?: string | null;
  gradcamBase64?: string | null;
}

export function GradCamViewer({
  originalUrl,
  heatmapBase64,
  gradcamBase64,
}: GradCamViewerProps) {
  if (!gradcamBase64 && !heatmapBase64) return null;
  return (
    <div className="rounded-xl border border-stone-200 bg-white p-5">
      <h3 className="text-base font-semibold text-stone-900">
        Model Activation Map (Optional Grad-CAM)
      </h3>
      <p className="mt-1 text-xs text-stone-500">
        Visualises which image regions activated the neural network. This shows model activation only and does not prove biological disease symptom reasoning.
      </p>
      <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div>
          <p className="mb-1.5 text-xs font-medium text-stone-600">Original Leaf Image</p>
          <img
            src={originalUrl}
            alt="Original leaf"
            className="max-h-56 w-full rounded-lg border border-stone-200 bg-stone-100 object-contain"
          />
        </div>
        {heatmapBase64 && (
          <div>
            <p className="mb-1.5 text-xs font-medium text-stone-600">Grad-CAM Heatmap</p>
            <img
              src={`data:image/png;base64,${heatmapBase64}`}
              alt="Grad-CAM heatmap"
              className="max-h-56 w-full rounded-lg border border-stone-200 bg-stone-100 object-contain"
            />
          </div>
        )}
        {gradcamBase64 && (
          <div>
            <p className="mb-1.5 text-xs font-medium text-stone-600">Combined Overlay</p>
            <img
              src={`data:image/png;base64,${gradcamBase64}`}
              alt="Grad-CAM overlay"
              className="max-h-56 w-full rounded-lg border border-stone-200 bg-stone-100 object-contain"
            />
          </div>
        )}
      </div>
    </div>
  );
}
