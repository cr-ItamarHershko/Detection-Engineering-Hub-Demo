"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge, TypeBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { ReleaseSummary, CompareResult } from "@/types/api";

export default function ComparePage() {
  const [releases, setReleases] = useState<ReleaseSummary[]>([]);
  const [idA, setIdA] = useState<number | null>(null);
  const [idB, setIdB] = useState<number | null>(null);
  const [result, setResult] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.listReleases(50).then((data) => setReleases(data as ReleaseSummary[]));
  }, []);

  const handleCompare = async () => {
    if (!idA || !idB) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.compareReleases(idA, idB) as CompareResult;
      setResult(data);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Compare failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Compare Releases</h1>

      <Card>
        <CardHeader><CardTitle>Select Releases</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-sm font-medium">Release A (older)</label>
              <select
                className="w-full rounded border p-2 text-sm"
                value={idA ?? ""}
                onChange={(e) => setIdA(Number(e.target.value) || null)}
              >
                <option value="">Select...</option>
                {releases.map((r) => (
                  <option key={r.id} value={r.id}>
                    v{r.version} — {r.release_type} ({r.status})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">Release B (newer)</label>
              <select
                className="w-full rounded border p-2 text-sm"
                value={idB ?? ""}
                onChange={(e) => setIdB(Number(e.target.value) || null)}
              >
                <option value="">Select...</option>
                {releases.map((r) => (
                  <option key={r.id} value={r.id}>
                    v{r.version} — {r.release_type} ({r.status})
                  </option>
                ))}
              </select>
            </div>
          </div>
          <Button onClick={handleCompare} disabled={!idA || !idB || loading}>
            {loading ? "Comparing..." : "Compare"}
          </Button>
          {error && <p className="text-sm text-red-600">{error}</p>}
        </CardContent>
      </Card>

      {result && (
        <>
          <Card>
            <CardHeader><CardTitle>Comparison Summary</CardTitle></CardHeader>
            <CardContent>
              <p className="mb-4 text-sm text-slate-600">{result.summary}</p>
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="rounded border p-3">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="font-medium">v{result.release_a.version}</span>
                    <TypeBadge type={result.release_a.release_type} />
                    <StatusBadge status={result.release_a.status} />
                  </div>
                  <p className="text-sm text-slate-500">{result.release_a.item_count} rules</p>
                </div>
                <div className="rounded border p-3">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="font-medium">v{result.release_b.version}</span>
                    <TypeBadge type={result.release_b.release_type} />
                    <StatusBadge status={result.release_b.status} />
                  </div>
                  <p className="text-sm text-slate-500">{result.release_b.item_count} rules</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-4 sm:grid-cols-3">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-green-600">Added ({result.added.length})</CardTitle>
              </CardHeader>
              <CardContent>
                {result.added.length === 0 ? (
                  <p className="text-sm text-slate-400">None</p>
                ) : (
                  <ul className="space-y-1 text-sm">
                    {result.added.map((item) => (
                      <li key={item.id}>+ {item.rule_name}</li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-amber-600">Modified ({result.modified.length})</CardTitle>
              </CardHeader>
              <CardContent>
                {result.modified.length === 0 ? (
                  <p className="text-sm text-slate-400">None</p>
                ) : (
                  <ul className="space-y-1 text-sm">
                    {result.modified.map((item) => (
                      <li key={item.rule_name}>~ {item.rule_name}</li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-red-600">Removed ({result.removed.length})</CardTitle>
              </CardHeader>
              <CardContent>
                {result.removed.length === 0 ? (
                  <p className="text-sm text-slate-400">None</p>
                ) : (
                  <ul className="space-y-1 text-sm">
                    {result.removed.map((item) => (
                      <li key={item.id}>- {item.rule_name}</li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
