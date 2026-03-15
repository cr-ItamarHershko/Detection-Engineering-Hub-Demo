"use client";

import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { Alert, AlertDescription } from "@/components/ui/alert";

const CHART_COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899"];

interface Overview {
  total_releases: number;
  total_rules: number;
  contributors_count: number;
  published_releases: number;
}

interface PeriodCount {
  period?: string;
  format?: string;
  type?: string;
  status?: string;
  count: number;
}

interface Contributor {
  created_by: string;
  count: number;
  last_activity: string | null;
}

export default function StatisticsPage() {
  const [months, setMonths] = useState(12);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [rulesOverTime, setRulesOverTime] = useState<PeriodCount[]>([]);
  const [byFormat, setByFormat] = useState<PeriodCount[]>([]);
  const [byType, setByType] = useState<PeriodCount[]>([]);
  const [byStatus, setByStatus] = useState<PeriodCount[]>([]);
  const [contributors, setContributors] = useState<Contributor[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    Promise.all([
      api.getStatisticsOverview(months),
      api.getStatisticsRulesOverTime(months),
      api.getStatisticsByFormat(months),
      api.getStatisticsByType(months),
      api.getStatisticsByStatus(months),
      api.getStatisticsContributors(months),
    ])
      .then(([ov, rot, bf, bt, bs, contrib]) => {
        setOverview(ov as Overview);
        setRulesOverTime((rot as PeriodCount[]).map((r) => ({ ...r, period: r.period || "" })));
        setByFormat(bf as PeriodCount[]);
        setByType(bt as PeriodCount[]);
        setByStatus(bs as PeriodCount[]);
        setContributors(contrib as Contributor[]);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [months]);

  if (loading && !overview) {
    return (
      <div className="flex min-h-[40vh] items-center justify-center">
        <p className="text-slate-500">Loading statistics...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Statistics</h1>
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-500">Period:</span>
          {[3, 6, 12].map((m) => (
            <Button
              key={m}
              variant={months === m ? "default" : "outline"}
              size="sm"
              onClick={() => setMonths(m)}
            >
              Last {m} months
            </Button>
          ))}
        </div>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {overview && (
        <>
          <div className="grid gap-4 md:grid-cols-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-slate-500">
                  Total Rules Published
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{overview.total_rules}</div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-slate-500">Total Releases</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{overview.total_releases}</div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-slate-500">
                  Published Releases
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-green-600">
                  {overview.published_releases}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-slate-500">
                  Active Contributors
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">{overview.contributors_count}</div>
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-6 md:grid-cols-1">
            <Card>
              <CardHeader>
                <CardTitle>Rules Published Over Time</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-[300px]">
                  {rulesOverTime.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={rulesOverTime}>
                        <CartesianGrid strokeDasharray="3 3" className="stroke-slate-200" />
                        <XAxis dataKey="period" className="text-xs" />
                        <YAxis className="text-xs" />
                        <Tooltip />
                        <Bar dataKey="count" fill={CHART_COLORS[0]} name="Rules" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="flex h-full items-center justify-center text-slate-500">
                      No data for this period
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>By Format</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-[260px]">
                  {byFormat.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={byFormat}
                          dataKey="count"
                          nameKey="format"
                          cx="50%"
                          cy="50%"
                          outerRadius={80}
                          label={(entry) => `${(entry as { format?: string; count?: number }).format}: ${(entry as { format?: string; count?: number }).count}`}
                        >
                          {byFormat.map((_, i) => (
                            <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="flex h-full items-center justify-center text-slate-500">
                      No data for this period
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle>By Release Type</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="h-[260px]">
                  {byType.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={byType}
                          dataKey="count"
                          nameKey="type"
                          cx="50%"
                          cy="50%"
                          outerRadius={80}
                          label={(entry) => `${(entry as { type?: string; count?: number }).type}: ${(entry as { type?: string; count?: number }).count}`}
                        >
                          {byType.map((_, i) => (
                            <Cell key={i} fill={CHART_COLORS[(i + 1) % CHART_COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip />
                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  ) : (
                    <p className="flex h-full items-center justify-center text-slate-500">
                      No data for this period
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Release Status Distribution</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-[260px]">
                {byStatus.length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={byStatus} layout="vertical" margin={{ left: 80 }}>
                      <CartesianGrid strokeDasharray="3 3" className="stroke-slate-200" />
                      <XAxis type="number" className="text-xs" />
                      <YAxis type="category" dataKey="status" width={70} className="text-xs" />
                      <Tooltip />
                      <Bar dataKey="count" fill={CHART_COLORS[2]} name="Releases" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="flex h-full items-center justify-center text-slate-500">
                    No data for this period
                  </p>
                )}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Top Contributors</CardTitle>
            </CardHeader>
            <CardContent>
              {contributors.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b text-left text-slate-500">
                        <th className="pb-2 pr-4">Contributor</th>
                        <th className="pb-2 pr-4">Releases</th>
                        <th className="pb-2">Last Activity</th>
                      </tr>
                    </thead>
                    <tbody>
                      {contributors.map((c) => (
                        <tr key={c.created_by} className="border-b last:border-0">
                          <td className="py-3 pr-4 font-medium">{c.created_by}</td>
                          <td className="py-3 pr-4">{c.count}</td>
                          <td className="py-3 text-slate-500">
                            {c.last_activity
                              ? new Date(c.last_activity).toLocaleDateString()
                              : "—"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="text-slate-500">No contributors in this period.</p>
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
