"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { api } from "@/lib/api";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertCircle, CheckCircle2, AlertTriangle } from "lucide-react";

const YARA_EXAMPLE = `rule ExampleRule {
  meta:
    id = "12345"
    author = "detection-team"
    creation_date = "2024-01-15"
    score = 75
    stability = "stable"
    description = "Detects suspicious activity"
    classification = "trojan"
    tags = "malware"
    mitre = "T1059"
  strings:
    $a = "suspicious"
  condition:
    $a
}`;

const SIGMA_EXAMPLE = `title: Suspicious PowerShell
id: abc-123-def
author: detection-team
description: Detects suspicious PowerShell execution
date: 2024/01/15
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    Image|endswith: '\\\\powershell.exe'
    CommandLine|contains: '-enc'
  condition: selection
level: high
tags:
  - attack.execution
  - attack.t1059.001`;

interface ValidationIssue {
  message: string;
  field: string | null;
  line: number | null;
}

interface ValidationResponse {
  format: string;
  valid: boolean;
  errors: ValidationIssue[];
  warnings: ValidationIssue[];
}

export default function ValidationPage() {
  const [content, setContent] = useState("");
  const [result, setResult] = useState<ValidationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleValidate = () => {
    if (!content.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    api
      .validateRule(content)
      .then((data) => setResult(data as ValidationResponse))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  const formatBadge =
    result?.format === "yara"
      ? "YARA"
      : result?.format === "sigma"
        ? "SIGMA"
        : result?.format === "unknown"
          ? "UNKNOWN"
          : null;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Syntax Validation</h1>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Rule Input</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <textarea
              className="min-h-[320px] w-full resize-y rounded-md border bg-slate-50 p-3 font-mono text-sm"
              placeholder="Paste your YARA or Sigma rule here..."
              value={content}
              onChange={(e) => setContent(e.target.value)}
              rows={20}
            />
            <Button onClick={handleValidate} disabled={loading}>
              {loading ? "Validating..." : "Validate"}
            </Button>
          </CardContent>
        </Card>

        <div className="space-y-4">
          {result && (
            <>
              <div className="flex items-center gap-2">
                <span className="text-sm text-slate-500">Detected format:</span>
                <Badge variant={formatBadge === "UNKNOWN" ? "destructive" : "secondary"}>
                  {formatBadge}
                </Badge>
              </div>

              {result.valid && result.errors.length === 0 && (
                <Alert className="border-green-200 bg-green-50">
                  <CheckCircle2 className="h-4 w-4 text-green-600" />
                  <AlertDescription className="text-green-800">
                    Rule is valid with no errors.
                    {result.warnings.length > 0 && ` (${result.warnings.length} warning(s))`}
                  </AlertDescription>
                </Alert>
              )}

              {result.errors.length > 0 && (
                <Card className="border-red-200">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-red-700">
                      <AlertCircle className="h-5 w-5" />
                      Errors ({result.errors.length})
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {result.errors.map((e, i) => (
                        <li key={i} className="flex items-start gap-2 text-sm text-red-700">
                          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                          <span>
                            {e.field && <strong>{e.field}: </strong>}
                            {e.message}
                            {e.line != null && ` (line ${e.line})`}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              )}

              {result.warnings.length > 0 && (
                <Card className="border-amber-200">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-amber-700">
                      <AlertTriangle className="h-5 w-5" />
                      Warnings ({result.warnings.length})
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {result.warnings.map((w, i) => (
                        <li key={i} className="flex items-start gap-2 text-sm text-amber-700">
                          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
                          <span>
                            {w.field && <strong>{w.field}: </strong>}
                            {w.message}
                            {w.line != null && ` (line ${w.line})`}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              )}

              <p className="text-sm text-slate-500">
                Summary: {result.errors.length} error(s), {result.warnings.length} warning(s)
              </p>
            </>
          )}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Examples</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-6 md:grid-cols-2">
          <div>
            <h4 className="mb-2 font-medium">YARA</h4>
            <pre className="max-h-64 overflow-auto rounded-md bg-slate-100 p-3 text-xs">
              {YARA_EXAMPLE}
            </pre>
            <Button
              variant="outline"
              size="sm"
              className="mt-2"
              onClick={() => setContent(YARA_EXAMPLE)}
            >
              Copy to input
            </Button>
          </div>
          <div>
            <h4 className="mb-2 font-medium">Sigma</h4>
            <pre className="max-h-64 overflow-auto rounded-md bg-slate-100 p-3 text-xs">
              {SIGMA_EXAMPLE}
            </pre>
            <Button
              variant="outline"
              size="sm"
              className="mt-2"
              onClick={() => setContent(SIGMA_EXAMPLE)}
            >
              Copy to input
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
