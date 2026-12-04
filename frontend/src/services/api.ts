export interface HealthResponse {
  status: "ok" | "degraded";
  model_loaded: boolean;
  architecture?: string;
  num_classes?: number;
  detail?: string;
}

export interface QualityMetrics {
  blur_variance: number;
  brightness: number;
  contrast: number;
}

export interface AnalyzeSuccessResponse {
  status: "success";
  predicted_class: string;
  crop: string;
  condition_name: string;
  condition_type: "disease" | "pest" | "healthy";
  is_healthy: boolean;
  confidence: number;
  crop_mismatch_warning: boolean;
  crop_mismatch_message?: string | null;
  disclaimer: string;
  description?: string;
  symptoms: string[];
  preventive_measures: string[];
  source_title: string;
  source_institution: string;
  source_url: string;
  applicability_note: string;
  requires_kvk_referral: boolean;
  quality_metrics?: QualityMetrics;
  gradcam_heatmap_base64?: string | null;
  gradcam_base64?: string | null;
}

export interface AnalyzeQualityRejectedResponse {
  status: "rejected_quality";
  reason: string;
  message: string;
  retake_tips: string[];
  quality_metrics?: QualityMetrics;
}

export interface AnalyzeLowConfidenceResponse {
  status: "low_confidence";
  confidence: number;
  message: string;
  kvk_url: string;
  quality_metrics?: QualityMetrics;
}

export type AnalyzeResponse =
  | AnalyzeSuccessResponse
  | AnalyzeQualityRejectedResponse
  | AnalyzeLowConfidenceResponse;

export interface HistoryItem {
  id: number;
  created_at: string;
  status: string;
  crop: string | null;
  condition_name: string | null;
  condition_type: string | null;
  is_healthy: boolean | null;
  confidence: number | null;
}

export interface AnalyticsResponse {
  total_scans: number;
  healthy_count: number;
  affected_count: number;
  rejected_or_uncertain_count: number;
  top_conditions: { label: string; count: number }[];
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch("/api/health");
  return res.json();
}

export async function analyzeLeafImage(
  file: File,
  cropHint: string,
  includeGradcam: boolean
): Promise<AnalyzeResponse> {
  const form = new FormData();
  form.append("file", file);
  if (cropHint && cropHint !== "Not specified") {
    form.append("crop_hint", cropHint);
  }
  form.append("include_gradcam", String(includeGradcam));

  const res = await fetch("/api/analyze", {
    method: "POST",
    body: form,
  });

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || `Request failed with status ${res.status}`);
  }
  return data as AnalyzeResponse;
}

export async function fetchHistory(): Promise<HistoryItem[]> {
  const res = await fetch("/api/history");
  if (!res.ok) return [];
  const data = await res.json();
  return data.items || [];
}

export async function fetchAnalytics(): Promise<AnalyticsResponse> {
  const res = await fetch("/api/analytics");
  if (!res.ok) {
    return {
      total_scans: 0,
      healthy_count: 0,
      affected_count: 0,
      rejected_or_uncertain_count: 0,
      top_conditions: [],
    };
  }
  return res.json();
}
