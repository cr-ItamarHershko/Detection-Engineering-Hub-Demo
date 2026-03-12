"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge, TypeBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { ReleaseSummary } from "@/types/api";

export default function HistoryPage() {
  const [releases, setReleases] = useState<ReleaseSummary[]>([]);
  const [months, setMonths] = useState(6);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .getReleaseHistory(months)
      .then((data) => setReleases(data as ReleaseSummary[]))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [months]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Release History</h1>
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-500">Show:</span>
          {[3, 6, 12].map((m) => (
            <Button
              key={m}
              variant={months === m ? "default" : "outline"}
              size="sm"
              onClick={() => setMonths(m)}
            >
              {m} months
            </Button>
          ))}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>
            {releases.length} releases in the last {months} months
          </CardTitle>
        </CardHeader>
        <CardContent>
          {loading && <p className="text-slate-500">Loading...</p>}
          {error && <p className="text-red-600">{error}</p>}
          {!loading && releases.length === 0 && (
            <p className="text-slate-500">No releases found in this period.</p>
          )}
          {releases.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-slate-500">
                    <th className="pb-2 pr-4">Version</th>
                    <th className="pb-2 pr-4">Type</th>
                    <th className="pb-2 pr-4">Status</th>
                    <th className="pb-2 pr-4">Rules</th>
                    <th className="pb-2 pr-4">Jira</th>
                    <th className="pb-2 pr-4">Created By</th>
                    <th className="pb-2 pr-4">Date</th>
                    <th className="pb-2"></th>
                  </tr>
                </thead>
                <tbody>
                  {releases.map((r) => (
                    <tr key={r.id} className="border-b last:border-0">
                      <td className="py-3 pr-4 font-medium">v{r.version}</td>
                      <td className="py-3 pr-4"><TypeBadge type={r.release_type} /></td>
                      <td className="py-3 pr-4"><StatusBadge status={r.status} /></td>
                      <td className="py-3 pr-4">{r.item_count}</td>
                      <td className="py-3 pr-4 text-slate-500">{r.jira_epic_key || "—"}</td>
                      <td className="py-3 pr-4 text-slate-500">{r.created_by || "—"}</td>
                      <td className="py-3 pr-4 text-slate-500">
                        {new Date(r.created_at).toLocaleDateString()}
                      </td>
                      <td className="py-3">
                        <Link href={`/releases/${r.id}`}>
                          <Button variant="outline" size="sm">View</Button>
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
