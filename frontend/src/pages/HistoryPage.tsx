import { useEffect, useState } from "react";
import { fetchHistory, type HistoryItem } from "../services/api";

export function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHistory()
      .then(setItems)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-stone-900">Recent Screening History</h1>
        <p className="mt-1 text-sm text-stone-600">
          Anonymized local SQLite log (up to 50 recent scans). No personal information is collected.
        </p>
      </div>

      {loading ? (
        <p className="text-sm text-stone-500">Loading history...</p>
      ) : items.length === 0 ? (
        <div className="rounded-xl border border-stone-200 bg-white p-6 text-sm text-stone-600">
          No scans recorded yet.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-stone-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-stone-200 bg-stone-50 text-xs uppercase text-stone-600">
              <tr>
                <th className="px-4 py-3">Date (UTC)</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Crop</th>
                <th className="px-4 py-3">Condition</th>
                <th className="px-4 py-3">Confidence</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-200">
              {items.map((item) => (
                <tr key={item.id}>
                  <td className="px-4 py-2.5 text-xs text-stone-500">
                    {new Date(item.created_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-2.5 font-medium">{item.status}</td>
                  <td className="px-4 py-2.5">{item.crop || "—"}</td>
                  <td className="px-4 py-2.5">{item.condition_name || "—"}</td>
                  <td className="px-4 py-2.5">
                    {item.confidence !== null ? `${Math.round(item.confidence * 100)}%` : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
