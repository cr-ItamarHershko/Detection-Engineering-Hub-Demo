"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge, TypeBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { ReleaseSummary } from "@/types/api";

export default function DashboardPage() {
  const [releases, setReleases] = useState<ReleaseSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listReleases(10)
      .then((data) => setReleases(data as ReleaseSummary[]))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const published = releases.filter((r) => r.status === "published").length;
  const pending = releases.filter((r) => r.status === "pending_publish").length;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <Link href="/upload">
          <Button>New Release</Button>
        </Link>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-slate-500">Total Releases</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{releases.length}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-slate-500">Published</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-green-600">{published}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-slate-500">Awaiting Publish</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-amber-600">{pending}</div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent Releases</CardTitle>
        </CardHeader>
        <CardContent>
          {loading && <p className="text-slate-500">Loading...</p>}
          {error && <p className="text-red-600">Error: {error}</p>}
          {!loading && releases.length === 0 && (
            <p className="text-slate-500">
              No releases yet.{" "}
              <Link href="/upload" className="text-blue-600 underline">
                Create your first release
              </Link>
            </p>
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
                    <th className="pb-2 pr-4">Created</th>
                    <th className="pb-2"></th>
                  </tr>
                </thead>
                <tbody>
                  {releases.map((r) => (
                    <tr key={r.id} className="border-b last:border-0">
                      <td className="py-3 pr-4 font-medium">v{r.version}</td>
                      <td className="py-3 pr-4">
                        <TypeBadge type={r.release_type} />
                      </td>
                      <td className="py-3 pr-4">
                        <StatusBadge status={r.status} />
                      </td>
                      <td className="py-3 pr-4">{r.item_count}</td>
                      <td className="py-3 pr-4 text-slate-500">{r.jira_epic_key || "—"}</td>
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
