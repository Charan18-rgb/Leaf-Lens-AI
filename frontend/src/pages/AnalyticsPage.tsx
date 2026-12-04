import { useEffect, useState } from "react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { fetchAnalytics, type AnalyticsResponse } from "../services/api";

export function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsResponse | null>(null);

  useEffect(() => {
    fetchAnalytics().then(setData);
  }, []);

  if (!data) {
    return <p className="text-sm text-stone-500">Loading analytics...</p>;
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-stone-900">Local Screening Analytics</h1>
        <p className="mt-1 text-sm text-stone-600">
          Aggregate summary of anonymized local screening sessions.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-4">
        <div className="rounded-xl border border-stone-200 bg-white p-4">
          <p className="text-xs text-stone-500">Total Scans</p>
          <p className="mt-1 text-2xl font-bold text-stone-900">{data.total_scans}</p>
        </div>
        <div className="rounded-xl border border-stone-200 bg-white p-4">
          <p className="text-xs text-stone-500">No Supported Disease</p>
          <p className="mt-1 text-2xl font-bold text-emerald-700">{data.healthy_count}</p>
        </div>
        <div className="rounded-xl border border-stone-200 bg-white p-4">
          <p className="text-xs text-stone-500">Condition Flagged</p>
          <p className="mt-1 text-2xl font-bold text-rose-700">{data.affected_count}</p>
        </div>
        <div className="rounded-xl border border-stone-200 bg-white p-4">
          <p className="text-xs text-stone-500">Quality / Low-Conf Rejected</p>
          <p className="mt-1 text-2xl font-bold text-amber-700">{data.rejected_or_uncertain_count}</p>
        </div>
      </div>

      <div className="rounded-xl border border-stone-200 bg-white p-5">
        <h2 className="text-base font-semibold text-stone-900">Most Frequent Screened Categories</h2>
        {data.top_conditions.length === 0 ? (
          <p className="mt-3 text-sm text-stone-500">Run at least one successful screening to see chart data.</p>
        ) : (
          <div className="mt-4 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.top_conditions}>
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#047857" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
}
