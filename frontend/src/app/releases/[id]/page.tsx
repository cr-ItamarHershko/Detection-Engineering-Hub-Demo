"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Separator } from "@/components/ui/separator";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { StatusBadge, TypeBadge } from "@/components/status-badge";
import { api } from "@/lib/api";
import type { Release } from "@/types/api";

export default function ReleaseDetailPage() {
  const params = useParams();
  const releaseId = Number(params.id);
  const [release, setRelease] = useState<Release | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Commit confirmation
  const [commitHash, setCommitHash] = useState("");
  const [confirming, setConfirming] = useState(false);
  const [confirmError, setConfirmError] = useState<string | null>(null);
  const [confirmSuccess, setConfirmSuccess] = useState(false);

  useEffect(() => {
    api
      .getRelease(releaseId)
      .then((data) => setRelease(data as Release))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [releaseId]);

  const handleConfirm = async () => {
    setConfirming(true);
    setConfirmError(null);
    try {
      await api.confirmPublish(releaseId, commitHash);
      setConfirmSuccess(true);
      // Refresh release data
      const updated = await api.getRelease(releaseId);
      setRelease(updated as Release);
    } catch (e: unknown) {
      setConfirmError(e instanceof Error ? e.message : "Confirmation failed");
    } finally {
      setConfirming(false);
    }
  };

  if (loading) return <p className="text-slate-500">Loading...</p>;
  if (error) return <p className="text-red-600">Error: {error}</p>;
  if (!release) return <p className="text-slate-500">Release not found</p>;

  const diff = (release.package_metadata as Record<string, unknown>)?.diff as
    | { entries: Array<{ change_type: string }>; summary: string }
    | undefined;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex items-center gap-3">
        <h1 className="text-2xl font-bold">Release v{release.version}</h1>
        <TypeBadge type={release.release_type} />
        <StatusBadge status={release.status} />
      </div>

      {/* Overview */}
      <Card>
        <CardHeader><CardTitle>Overview</CardTitle></CardHeader>
        <CardContent className="grid gap-4 sm:grid-cols-2">
          <div>
            <span className="text-sm text-slate-500">Created by</span>
            <p className="font-medium">{release.created_by || "—"}</p>
          </div>
          <div>
            <span className="text-sm text-slate-500">Created at</span>
            <p className="font-medium">{new Date(release.created_at).toLocaleString()}</p>
          </div>
          <div>
            <span className="text-sm text-slate-500">Rules</span>
            <p className="font-medium">{release.items.length}</p>
          </div>
          <div>
            <span className="text-sm text-slate-500">Jira Epic</span>
            <p className="font-medium">
              {release.jira_epic_key ? (
                release.jira_epic_url ? (
                  <a href={release.jira_epic_url} target="_blank" rel="noopener noreferrer" className="text-blue-600 underline">
                    {release.jira_epic_key}
                  </a>
                ) : (
                  release.jira_epic_key
                )
              ) : (
                "—"
              )}
            </p>
          </div>
          {release.description && (
            <div className="sm:col-span-2">
              <span className="text-sm text-slate-500">Description</span>
              <p>{release.description}</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Diff summary */}
      {diff && (
        <Card>
          <CardHeader><CardTitle>Change Preview</CardTitle></CardHeader>
          <CardContent>
            <p className="mb-3 text-sm text-slate-600">{diff.summary}</p>
            <div className="flex gap-4 text-sm">
              <span className="text-green-600">
                +{diff.entries.filter((e) => e.change_type === "added").length} added
              </span>
              <span className="text-amber-600">
                ~{diff.entries.filter((e) => e.change_type === "modified").length} modified
              </span>
              <span className="text-red-600">
                -{diff.entries.filter((e) => e.change_type === "removed").length} removed
              </span>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Rules */}
      <Card>
        <CardHeader><CardTitle>Rules ({release.items.length})</CardTitle></CardHeader>
        <CardContent>
          <div className="max-h-80 overflow-y-auto rounded border">
            {release.items.map((item) => (
              <div key={item.id} className="flex items-center justify-between border-b px-3 py-2 last:border-0 text-sm">
                <div>
                  <span className="font-medium">{item.rule_name}</span>
                  <span className="ml-2 text-xs text-slate-400">{item.rule_format}</span>
                </div>
                <span className={
                  item.change_type === "added"
                    ? "text-green-600"
                    : item.change_type === "modified"
                    ? "text-amber-600"
                    : item.change_type === "removed"
                    ? "text-red-600"
                    : "text-slate-400"
                }>
                  {item.change_type || "unchanged"}
                </span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Git Instructions */}
      {release.status === "pending_publish" && (
        <>
          <Card>
            <CardHeader><CardTitle>Suggested Commit Message</CardTitle></CardHeader>
            <CardContent>
              <pre className="rounded bg-slate-50 p-3 text-sm whitespace-pre-wrap">{release.suggested_commit_message}</pre>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>Manual Git Instructions</CardTitle></CardHeader>
            <CardContent>
              <Alert className="mb-4">
                <AlertDescription>
                  The Detection Hub does NOT commit or push on your behalf.
                  Follow these instructions to publish manually.
                </AlertDescription>
              </Alert>
              <pre className="rounded bg-slate-900 p-4 text-sm text-green-400 whitespace-pre-wrap overflow-x-auto">
                {release.git_instructions}
              </pre>
            </CardContent>
          </Card>

          <Separator />

          {/* Commit Confirmation — user confirms THEY committed */}
          <Card>
            <CardHeader><CardTitle>Confirm Your Manual Commit</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <Alert>
                <AlertDescription>
                  This platform does not commit or push code. After you have run the git commands
                  above in your own terminal, paste your commit hash here to record it.
                </AlertDescription>
              </Alert>
              {confirmError && (
                <Alert variant="destructive">
                  <AlertDescription>{confirmError}</AlertDescription>
                </Alert>
              )}
              {confirmSuccess && (
                <Alert>
                  <AlertDescription className="text-green-700">
                    Your commit has been recorded. The release is now marked as published.
                  </AlertDescription>
                </Alert>
              )}
              <div>
                <Label htmlFor="commitHash">Your Commit Hash (from <code className="text-xs">git rev-parse HEAD</code>)</Label>
                <Input
                  id="commitHash"
                  value={commitHash}
                  onChange={(e) => setCommitHash(e.target.value)}
                  placeholder="e.g. a1b2c3d4e5f6789..."
                  className="mt-1 font-mono"
                  maxLength={64}
                />
              </div>
              <Button
                onClick={handleConfirm}
                disabled={commitHash.length < 7 || confirming}
              >
                {confirming ? "Verifying..." : "I Have Committed — Record My Hash"}
              </Button>
            </CardContent>
          </Card>
        </>
      )}

      {/* Published state */}
      {release.publish_confirmation && (
        <Card>
          <CardHeader><CardTitle>Publish Confirmation</CardTitle></CardHeader>
          <CardContent className="grid gap-2 text-sm">
            <div>
              <span className="text-slate-500">Commit Hash: </span>
              <code className="font-mono">{release.publish_confirmation.commit_hash}</code>
            </div>
            <div>
              <span className="text-slate-500">Confirmed by: </span>
              <span>{release.publish_confirmation.confirmed_by}</span>
            </div>
            <div>
              <span className="text-slate-500">Confirmed at: </span>
              <span>{new Date(release.publish_confirmation.confirmed_at).toLocaleString()}</span>
            </div>
          </CardContent>
        </Card>
      )}

      {/* AI Summary */}
      {release.ai_summary && (
        <Card>
          <CardHeader><CardTitle>AI Summary</CardTitle></CardHeader>
          <CardContent>
            <p className="mb-2 text-xs text-slate-400">
              Generated from deterministic release data only. Raw data is shown above.
            </p>
            <div className="prose prose-sm max-w-none whitespace-pre-wrap">{release.ai_summary}</div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
