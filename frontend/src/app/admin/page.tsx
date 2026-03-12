"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { api } from "@/lib/api";
import type { Engine, Repository } from "@/types/api";

export default function AdminPage() {
  const [engines, setEngines] = useState<Engine[]>([]);
  const [repos, setRepos] = useState<Repository[]>([]);
  const [newEngine, setNewEngine] = useState({ name: "", description: "" });
  const [newRepo, setNewRepo] = useState({ name: "", url: "", default_branch: "main" });
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    api.listEngines().then((d) => setEngines(d as Engine[]));
    api.listRepositories().then((d) => setRepos(d as Repository[]));
  }, []);

  const addEngine = async () => {
    if (!newEngine.name) return;
    try {
      await api.createEngine(newEngine);
      setNewEngine({ name: "", description: "" });
      setMessage("Engine created");
      api.listEngines().then((d) => setEngines(d as Engine[]));
    } catch (e: unknown) {
      setMessage(e instanceof Error ? e.message : "Failed");
    }
  };

  const addRepo = async () => {
    if (!newRepo.name) return;
    try {
      await api.createRepository(newRepo);
      setNewRepo({ name: "", url: "", default_branch: "main" });
      setMessage("Repository created");
      api.listRepositories().then((d) => setRepos(d as Repository[]));
    } catch (e: unknown) {
      setMessage(e instanceof Error ? e.message : "Failed");
    }
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="text-2xl font-bold">Admin / Config</h1>
      {message && <p className="text-sm text-blue-600">{message}</p>}

      <Card>
        <CardHeader><CardTitle>Engines</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          {engines.length === 0 && <p className="text-sm text-slate-500">No engines configured.</p>}
          {engines.map((e) => (
            <div key={e.id} className="flex items-center justify-between rounded border px-3 py-2">
              <div>
                <span className="font-medium">{e.name}</span>
                {e.description && <span className="ml-2 text-sm text-slate-400">{e.description}</span>}
              </div>
              <span className="text-xs text-slate-400">ID: {e.id}</span>
            </div>
          ))}
          <div className="flex gap-2">
            <div className="flex-1">
              <Label className="text-xs">Name</Label>
              <Input
                value={newEngine.name}
                onChange={(e) => setNewEngine((p) => ({ ...p, name: e.target.value }))}
                placeholder="e.g. CrowdStrike"
              />
            </div>
            <div className="flex-1">
              <Label className="text-xs">Description</Label>
              <Input
                value={newEngine.description}
                onChange={(e) => setNewEngine((p) => ({ ...p, description: e.target.value }))}
                placeholder="optional"
              />
            </div>
            <div className="flex items-end">
              <Button size="sm" onClick={addEngine}>Add</Button>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Repositories</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          {repos.length === 0 && <p className="text-sm text-slate-500">No repositories configured.</p>}
          {repos.map((r) => (
            <div key={r.id} className="flex items-center justify-between rounded border px-3 py-2">
              <div>
                <span className="font-medium">{r.name}</span>
                {r.url && <span className="ml-2 text-sm text-slate-400">{r.url}</span>}
              </div>
              <span className="text-xs text-slate-400">{r.default_branch}</span>
            </div>
          ))}
          <div className="flex gap-2">
            <div className="flex-1">
              <Label className="text-xs">Name</Label>
              <Input
                value={newRepo.name}
                onChange={(e) => setNewRepo((p) => ({ ...p, name: e.target.value }))}
                placeholder="e.g. detection-rules"
              />
            </div>
            <div className="flex-1">
              <Label className="text-xs">URL</Label>
              <Input
                value={newRepo.url}
                onChange={(e) => setNewRepo((p) => ({ ...p, url: e.target.value }))}
                placeholder="optional"
              />
            </div>
            <div className="flex items-end">
              <Button size="sm" onClick={addRepo}>Add</Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
