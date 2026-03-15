"use client";

import { useEffect, useState, useCallback } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Eye, EyeOff, Key, RefreshCw, Copy, CheckCircle2 } from "lucide-react";

const TAG_CHIPS = ["PS", "Executable", "Document", "Script", "Archive", "DLL", "Trojan", "PE", "PDF", "Office", "ELF", "macOS"];

const VT_KEY_STORAGE = "vt_api_key";

interface VtJob {
  id: string;
  status: string;
  num_matches: number;
  creation_date: number;
  corpus: string;
}

interface VtMatch {
  sha256: string;
  file_name: string;
  tags: string[];
  detection_ratio: string;
  malicious?: number;
  total?: number;
  first_submission_date: string;
}

function getAuthHeaders(vtKey?: string): Record<string, string> {
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : "";
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
  if (vtKey) headers["X-VT-Api-Key"] = vtKey;
  return headers;
}

async function vtFetch(path: string, options: RequestInit = {}, vtKey?: string) {
  const res = await fetch(`http://localhost:8000${path}`, {
    ...options,
    headers: { ...getAuthHeaders(vtKey), ...(options.headers || {}) },
  });
  if (!res.ok) throw new Error(`API error ${res.status}: ${res.statusText}`);
  return res.json();
}

export default function VirusTotalPage() {
  const [activeTab, setActiveTab] = useState<"submit" | "jobs">("submit");

  // API Key
  const [vtApiKey, setVtApiKey] = useState("");
  const [showKey, setShowKey] = useState(false);
  const [keyStored, setKeyStored] = useState(false);

  // Submit
  const [ruleContent, setRuleContent] = useState("");
  const [corpus, setCorpus] = useState<"main" | "goodware">("main");
  const [submitting, setSubmitting] = useState(false);
  const [submitResult, setSubmitResult] = useState<{ job?: VtJob; error?: string; configured?: boolean } | null>(null);

  // Jobs
  const [jobs, setJobs] = useState<VtJob[]>([]);
  const [jobsLoading, setJobsLoading] = useState(false);
  const [configured, setConfigured] = useState<boolean | null>(null);

  // Matches
  const [selectedJob, setSelectedJob] = useState<VtJob | null>(null);
  const [matches, setMatches] = useState<VtMatch[]>([]);
  const [matchesLoading, setMatchesLoading] = useState(false);
  const [selectedTags, setSelectedTags] = useState<string[]>([]);

  // Copy SHA feedback
  const [copiedSha, setCopiedSha] = useState<string | null>(null);

  const [error, setError] = useState<string | null>(null);

  // Load key from localStorage on mount
  useEffect(() => {
    const stored = localStorage.getItem(VT_KEY_STORAGE);
    if (stored) {
      setVtApiKey(stored);
      setKeyStored(true);
    }
  }, []);

  const saveKey = () => {
    const trimmed = vtApiKey.trim();
    if (trimmed) {
      localStorage.setItem(VT_KEY_STORAGE, trimmed);
      setKeyStored(true);
    } else {
      localStorage.removeItem(VT_KEY_STORAGE);
      setKeyStored(false);
    }
  };

  const clearKey = () => {
    setVtApiKey("");
    setKeyStored(false);
    localStorage.removeItem(VT_KEY_STORAGE);
  };

  const loadJobs = useCallback(() => {
    setJobsLoading(true);
    setError(null);
    const key = vtApiKey.trim() || undefined;
    vtFetch("/api/virustotal/retrohunt", {}, key)
      .then((data) => {
        setConfigured(data.configured ?? true);
        setJobs(data.jobs || []);
      })
      .catch((e) => setError(e.message))
      .finally(() => setJobsLoading(false));
  }, [vtApiKey]);

  useEffect(() => {
    if (activeTab === "jobs") loadJobs();
  }, [activeTab, loadJobs]);

  useEffect(() => {
    if (!selectedJob) { setMatches([]); return; }
    setMatchesLoading(true);
    const key = vtApiKey.trim() || undefined;
    const tagsParam = selectedTags.length > 0 ? `?tags=${selectedTags.join(",")}` : "";
    vtFetch(`/api/virustotal/retrohunt/${selectedJob.id}/matches${tagsParam}`, {}, key)
      .then((data) => setMatches(data.matches || []))
      .catch((e) => setError(e.message))
      .finally(() => setMatchesLoading(false));
  }, [selectedJob, selectedTags, vtApiKey]);

  const handleSubmit = () => {
    if (!ruleContent.trim()) return;
    setSubmitting(true);
    setSubmitResult(null);
    setError(null);
    const key = vtApiKey.trim() || undefined;
    vtFetch("/api/virustotal/retrohunt", {
      method: "POST",
      body: JSON.stringify({ content: ruleContent, corpus }),
    }, key)
      .then((data) => {
        setSubmitResult(data);
        setConfigured(data.configured ?? true);
        if (data.job) setJobs((prev) => [data.job, ...prev]);
      })
      .catch((e) => setError(e.message))
      .finally(() => setSubmitting(false));
  };

  const toggleTag = (tag: string) => {
    setSelectedTags((prev) => prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]);
  };

  const copySha = (sha: string) => {
    navigator.clipboard.writeText(sha).then(() => {
      setCopiedSha(sha);
      setTimeout(() => setCopiedSha(null), 2000);
    });
  };

  const statusColor = (s: string) => {
    if (s === "finished") return "default";
    if (s === "running") return "secondary";
    return "outline";
  };

  const detectionColor = (malicious: number, total: number) => {
    const pct = total > 0 ? malicious / total : 0;
    if (pct > 0.3) return "bg-red-500";
    if (pct > 0.05) return "bg-amber-500";
    return "bg-green-500";
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">VirusTotal Retrohunt</h1>
        <Badge variant={configured === false ? "outline" : "secondary"} className="text-xs">
          {configured === false ? "Demo Mode" : configured === true ? "VT Connected" : "Not checked"}
        </Badge>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* ── API Key Card ── */}
      <Card className="border-slate-200 bg-slate-50">
        <CardHeader className="pb-3">
          <CardTitle className="flex items-center gap-2 text-base">
            <Key className="h-4 w-4" />
            VirusTotal API Key
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center gap-2">
            <div className="relative flex-1 max-w-md">
              <Input
                type={showKey ? "text" : "password"}
                placeholder="Enter your VT API key (v3)..."
                value={vtApiKey}
                onChange={(e) => { setVtApiKey(e.target.value); setKeyStored(false); }}
                className="pr-10 font-mono text-sm"
              />
              <button
                type="button"
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                onClick={() => setShowKey(!showKey)}
              >
                {showKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            <Button size="sm" onClick={saveKey} disabled={!vtApiKey.trim()}>
              {keyStored ? <><CheckCircle2 className="mr-1 h-3 w-3" /> Saved</> : "Save Key"}
            </Button>
            {keyStored && (
              <Button size="sm" variant="outline" onClick={clearKey}>
                Clear
              </Button>
            )}
          </div>
          <p className="text-xs text-slate-500">
            Key is stored only in your browser (localStorage) and sent as a request header — never persisted on the server.
            {configured === false && " No key set — showing demo data."}
          </p>
        </CardContent>
      </Card>

      {/* ── Tabs ── */}
      <div className="flex gap-1 border-b">
        {(["submit", "jobs"] as const).map((tab) => (
          <Button
            key={tab}
            variant={activeTab === tab ? "default" : "ghost"}
            size="sm"
            className="rounded-b-none"
            onClick={() => setActiveTab(tab)}
          >
            {tab === "submit" ? "Submit Retrohunt" : "My Jobs"}
          </Button>
        ))}
      </div>

      {/* ── Submit Tab ── */}
      {activeTab === "submit" && (
        <Card>
          <CardHeader>
            <CardTitle>Submit YARA Retrohunt</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1">
              <Label>YARA Rule</Label>
              <textarea
                className="min-h-[220px] w-full resize-y rounded-md border bg-white p-3 font-mono text-sm focus:outline-none focus:ring-2 focus:ring-slate-300"
                placeholder={`rule MyRule {\n  meta:\n    author = "you"\n  strings:\n    $a = "suspicious"\n  condition:\n    $a\n}`}
                value={ruleContent}
                onChange={(e) => setRuleContent(e.target.value)}
                rows={14}
              />
            </div>
            <div className="flex flex-wrap items-center gap-4">
              <div className="flex items-center gap-2">
                <Label className="text-sm">Corpus:</Label>
                <select
                  className="rounded-md border px-3 py-2 text-sm bg-white"
                  value={corpus}
                  onChange={(e) => setCorpus(e.target.value as "main" | "goodware")}
                >
                  <option value="main">Main</option>
                  <option value="goodware">Goodware</option>
                </select>
              </div>
              <Button onClick={handleSubmit} disabled={submitting || !ruleContent.trim()}>
                {submitting ? "Submitting..." : "Submit Retrohunt"}
              </Button>
            </div>

            {submitResult && (
              <Alert className={submitResult.error ? "border-red-200 bg-red-50" : "border-green-200 bg-green-50"}>
                <AlertDescription>
                  {submitResult.error
                    ? `Error: ${submitResult.error}`
                    : submitResult.configured === false
                      ? `Demo mode — Job ID: ${submitResult.job?.id} (no real VT key)`
                      : `Job submitted: ${submitResult.job?.id} — Status: ${submitResult.job?.status}`}
                </AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      )}

      {/* ── Jobs Tab ── */}
      {activeTab === "jobs" && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-sm text-slate-500">
              {jobs.length} job{jobs.length !== 1 ? "s" : ""}
              {configured === false && " (demo data — enter API key above)"}
            </span>
            <Button variant="outline" size="sm" onClick={loadJobs} disabled={jobsLoading}>
              <RefreshCw className={`mr-1 h-3 w-3 ${jobsLoading ? "animate-spin" : ""}`} />
              Refresh
            </Button>
          </div>

          <div className="grid gap-6 lg:grid-cols-5">
            {/* Job list */}
            <div className="lg:col-span-2">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium text-slate-500">Jobs</CardTitle>
                </CardHeader>
                <CardContent>
                  {jobsLoading ? (
                    <p className="text-sm text-slate-500">Loading...</p>
                  ) : jobs.length === 0 ? (
                    <p className="text-sm text-slate-500">No jobs yet. Submit a YARA rule first.</p>
                  ) : (
                    <ul className="space-y-2">
                      {jobs.map((j) => (
                        <li
                          key={j.id}
                          className={`cursor-pointer rounded-md border p-3 transition-colors ${
                            selectedJob?.id === j.id
                              ? "border-blue-500 bg-blue-50"
                              : "hover:bg-slate-50"
                          }`}
                          onClick={() => setSelectedJob(j)}
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="truncate font-mono text-xs text-slate-700">{j.id}</span>
                            <Badge variant={statusColor(j.status)} className="shrink-0 text-xs">
                              {j.status}
                            </Badge>
                          </div>
                          <div className="mt-1 flex items-center gap-2 text-xs text-slate-500">
                            <span>{j.num_matches} matches</span>
                            <span>•</span>
                            <span className="capitalize">{j.corpus}</span>
                            {j.creation_date && (
                              <>
                                <span>•</span>
                                <span>{new Date(j.creation_date * 1000).toLocaleDateString()}</span>
                              </>
                            )}
                          </div>
                        </li>
                      ))}
                    </ul>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* Matches panel */}
            <div className="lg:col-span-3">
              {selectedJob ? (
                <Card>
                  <CardHeader className="pb-3">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-sm font-medium">
                        Matches — <span className="font-mono text-xs">{selectedJob.id}</span>
                      </CardTitle>
                      <Badge variant={statusColor(selectedJob.status)}>{selectedJob.status}</Badge>
                    </div>
                    <div className="flex flex-wrap gap-1 pt-2">
                      {TAG_CHIPS.map((tag) => (
                        <Button
                          key={tag}
                          variant={selectedTags.includes(tag) ? "default" : "outline"}
                          size="sm"
                          className="h-6 px-2 text-xs"
                          onClick={() => toggleTag(tag)}
                        >
                          {tag}
                        </Button>
                      ))}
                      {selectedTags.length > 0 && (
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-6 px-2 text-xs text-slate-500"
                          onClick={() => setSelectedTags([])}
                        >
                          Clear filters
                        </Button>
                      )}
                    </div>
                  </CardHeader>
                  <CardContent>
                    {matchesLoading ? (
                      <p className="text-sm text-slate-500">Loading matches...</p>
                    ) : matches.length === 0 ? (
                      <p className="text-sm text-slate-500">
                        {selectedTags.length > 0 ? "No matches for selected tags." : "No matches found."}
                      </p>
                    ) : (
                      <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                          <thead>
                            <tr className="border-b text-left text-xs font-medium text-slate-500">
                              <th className="pb-2 pr-3">File Name</th>
                              <th className="pb-2 pr-3">SHA256</th>
                              <th className="pb-2 pr-3">Tags</th>
                              <th className="pb-2 pr-3">Detection</th>
                              <th className="pb-2">First Seen</th>
                            </tr>
                          </thead>
                          <tbody>
                            {matches.map((m) => (
                              <tr key={m.sha256} className="border-b last:border-0 hover:bg-slate-50">
                                <td className="py-2 pr-3 font-medium max-w-[120px] truncate" title={m.file_name}>
                                  {m.file_name}
                                </td>
                                <td className="py-2 pr-3">
                                  <button
                                    type="button"
                                    className="flex items-center gap-1 font-mono text-xs text-slate-600 hover:text-slate-900"
                                    onClick={() => copySha(m.sha256)}
                                    title={m.sha256}
                                  >
                                    {m.sha256.slice(0, 10)}…
                                    {copiedSha === m.sha256
                                      ? <CheckCircle2 className="h-3 w-3 text-green-500" />
                                      : <Copy className="h-3 w-3 opacity-50" />}
                                  </button>
                                </td>
                                <td className="py-2 pr-3">
                                  <div className="flex flex-wrap gap-1">
                                    {(m.tags || []).slice(0, 3).map((t) => (
                                      <Badge key={t} variant="outline" className="px-1 py-0 text-xs">
                                        {t}
                                      </Badge>
                                    ))}
                                    {m.tags?.length > 3 && (
                                      <span className="text-xs text-slate-400">+{m.tags.length - 3}</span>
                                    )}
                                  </div>
                                </td>
                                <td className="py-2 pr-3">
                                  <div className="flex items-center gap-2">
                                    <div className="h-2 w-14 overflow-hidden rounded-full bg-slate-200">
                                      <div
                                        className={`h-full ${detectionColor(m.malicious ?? 0, m.total ?? 1)}`}
                                        style={{ width: `${m.total ? ((m.malicious ?? 0) / m.total) * 100 : 0}%` }}
                                      />
                                    </div>
                                    <span className="text-xs tabular-nums">{m.detection_ratio}</span>
                                  </div>
                                </td>
                                <td className="py-2 text-xs text-slate-500">
                                  {m.first_submission_date
                                    ? new Date(m.first_submission_date).toLocaleDateString()
                                    : "—"}
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ) : (
                <div className="flex h-full min-h-[200px] items-center justify-center rounded-md border border-dashed text-sm text-slate-400">
                  Select a job to view matches
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
