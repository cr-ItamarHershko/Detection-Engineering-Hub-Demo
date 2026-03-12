"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { api } from "@/lib/api";
import type { MultiUploadResult, ParsedRule, ReleaseType } from "@/types/api";

type Step = "upload" | "select" | "configure" | "review";

export default function UploadPage() {
  const router = useRouter();
  const [step, setStep] = useState<Step>("upload");
  const [files, setFiles] = useState<File[]>([]);
  const [parseResult, setParseResult] = useState<MultiUploadResult | null>(null);
  const [selectedRules, setSelectedRules] = useState<Set<string>>(new Set());
  const [releaseType, setReleaseType] = useState<ReleaseType>("sprint");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFiles(Array.from(e.target.files));
    }
  };

  const handleParse = async () => {
    if (files.length === 0) return;
    setLoading(true);
    setError(null);
    try {
      const result = await api.parseFiles(files) as MultiUploadResult;
      setParseResult(result);
      // Select all rules by default
      const allNames = new Set<string>();
      result.files.forEach((f) => f.rules.forEach((r: ParsedRule) => allNames.add(r.rule_name)));
      setSelectedRules(allNames);
      setStep("select");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Parse failed");
    } finally {
      setLoading(false);
    }
  };

  const toggleRule = (name: string) => {
    setSelectedRules((prev) => {
      const next = new Set(prev);
      if (next.has(name)) next.delete(name);
      else next.add(name);
      return next;
    });
  };

  const selectAll = () => {
    if (!parseResult) return;
    const all = new Set<string>();
    parseResult.files.forEach((f) => f.rules.forEach((r: ParsedRule) => all.add(r.rule_name)));
    setSelectedRules(all);
  };

  const selectNone = () => setSelectedRules(new Set());

  const handlePrepare = async () => {
    setLoading(true);
    setError(null);
    try {
      const release = await api.prepareRelease(
        files,
        releaseType,
        description,
        Array.from(selectedRules)
      );
      router.push(`/releases/${(release as { id: number }).id}`);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Prepare failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="text-2xl font-bold">Prepare New Release</h1>
      <p className="text-sm text-slate-500">
        Upload and validate detection rules. This does not publish anything — you will commit manually.
      </p>

      {/* Step indicator */}
      <div className="flex gap-2 text-sm">
        {([
          { key: "upload", label: "Upload" },
          { key: "select", label: "Select Rules" },
          { key: "configure", label: "Configure" },
        ] as { key: Step; label: string }[]).map((s, i) => (
          <div
            key={s.key}
            className={`rounded-full px-3 py-1 ${
              step === s.key ? "bg-slate-900 text-white" : "bg-slate-100 text-slate-500"
            }`}
          >
            {i + 1}. {s.label}
          </div>
        ))}
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Step 1: Upload */}
      {step === "upload" && (
        <Card>
          <CardHeader>
            <CardTitle>Upload Detection Packages</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="files">Select files (.json, .yar, .yara, .yml, .yaml)</Label>
              <Input
                id="files"
                type="file"
                multiple
                accept=".json,.yar,.yara,.yml,.yaml"
                onChange={handleFileChange}
                className="mt-1"
              />
            </div>
            {files.length > 0 && (
              <div className="text-sm text-slate-600">
                {files.length} file(s) selected: {files.map((f) => f.name).join(", ")}
              </div>
            )}
            <Button onClick={handleParse} disabled={files.length === 0 || loading}>
              {loading ? "Parsing..." : "Parse & Validate"}
            </Button>
          </CardContent>
        </Card>
      )}

      {/* Step 2: Select rules */}
      {step === "select" && parseResult && (
        <Card>
          <CardHeader>
            <CardTitle>Select Rules ({selectedRules.size} / {parseResult.total_rules})</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {parseResult.files.map((f) => (
              <div key={f.filename} className="space-y-2">
                <div className="flex items-center justify-between">
                  <h3 className="font-medium">{f.filename}</h3>
                  <span className="text-sm text-slate-500">
                    {f.rules_found} rules ({f.format})
                  </span>
                </div>
                {f.validation_errors.length > 0 && (
                  <div className="text-sm text-red-600">
                    {f.validation_errors.map((e, i) => <div key={i}>{e}</div>)}
                  </div>
                )}
                {f.validation_warnings.length > 0 && (
                  <div className="text-sm text-amber-600">
                    {f.validation_warnings.map((w, i) => <div key={i}>{w}</div>)}
                  </div>
                )}
                <div className="max-h-60 overflow-y-auto rounded border">
                  {f.rules.map((rule: ParsedRule) => (
                    <label
                      key={rule.rule_name}
                      className="flex cursor-pointer items-center gap-2 border-b px-3 py-2 last:border-0 hover:bg-slate-50"
                    >
                      <input
                        type="checkbox"
                        checked={selectedRules.has(rule.rule_name)}
                        onChange={() => toggleRule(rule.rule_name)}
                        className="h-4 w-4"
                      />
                      <span className="text-sm">{rule.rule_name}</span>
                      <span className="ml-auto text-xs text-slate-400">{rule.content_hash}</span>
                    </label>
                  ))}
                </div>
              </div>
            ))}
            <div className="flex gap-2">
              <Button variant="outline" size="sm" onClick={selectAll}>Select All</Button>
              <Button variant="outline" size="sm" onClick={selectNone}>Select None</Button>
            </div>
            <div className="flex gap-2">
              <Button variant="outline" onClick={() => setStep("upload")}>Back</Button>
              <Button onClick={() => setStep("configure")} disabled={selectedRules.size === 0}>
                Continue ({selectedRules.size} rules)
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Step 3: Configure */}
      {step === "configure" && (
        <Card>
          <CardHeader>
            <CardTitle>Configure Release</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Release Type</Label>
              <div className="mt-1 flex gap-4">
                <label className="flex items-center gap-2">
                  <input
                    type="radio"
                    name="releaseType"
                    value="sprint"
                    checked={releaseType === "sprint"}
                    onChange={() => setReleaseType("sprint")}
                  />
                  <span>Sprint Release</span>
                </label>
                <label className="flex items-center gap-2">
                  <input
                    type="radio"
                    name="releaseType"
                    value="hot_fix"
                    checked={releaseType === "hot_fix"}
                    onChange={() => setReleaseType("hot_fix")}
                  />
                  <span>Hot Fix</span>
                </label>
              </div>
            </div>
            <div>
              <Label htmlFor="description">Description (optional)</Label>
              <Textarea
                id="description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Brief description of what changed..."
                className="mt-1"
              />
            </div>
            <div className="flex gap-2">
              <Button variant="outline" onClick={() => setStep("select")}>Back</Button>
              <Button onClick={handlePrepare} disabled={loading}>
                {loading ? "Preparing..." : "Prepare Release"}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
