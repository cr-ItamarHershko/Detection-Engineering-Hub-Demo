const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

function getAuthHeaders(): Record<string, string> {
  if (typeof window === "undefined") return {};
  const token = localStorage.getItem("dh_token");
  if (!token) return {};
  return { Authorization: `Bearer ${token}` };
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...getAuthHeaders(),
      ...options?.headers,
    },
    ...options,
  });
  if (!res.ok) {
    if (res.status === 401 || res.status === 403) {
      // Token expired or insufficient permissions
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || `Unauthorized: ${res.status}`);
    }
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `API error: ${res.status}`);
  }
  return res.json();
}

export const api = {
  // Health
  health: () => request<{ status: string }>("/health"),

  // Upload
  parseFiles: async (files: File[]) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    const res = await fetch(`${API_BASE}/api/upload/parse-multiple`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: form,
    });
    if (!res.ok) throw new Error(`Upload failed: ${res.status}`);
    return res.json();
  },

  // Releases
  prepareRelease: async (
    files: File[],
    releaseType: string,
    description: string,
    selectedRules: string[],
    engineId?: number,
    repositoryId?: number,
  ) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    form.append("release_type", releaseType);
    form.append("description", description);
    form.append("selected_rules", selectedRules.join(","));
    if (engineId) form.append("engine_id", String(engineId));
    if (repositoryId) form.append("repository_id", String(repositoryId));
    const res = await fetch(`${API_BASE}/api/releases/prepare`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: form,
    });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || `Prepare failed: ${res.status}`);
    }
    return res.json();
  },

  getRelease: (id: number) => request(`/api/releases/${id}`),
  listReleases: (limit = 20, offset = 0) =>
    request(`/api/releases/?limit=${limit}&offset=${offset}`),

  confirmPublish: (releaseId: number, commitHash: string) =>
    request(`/api/releases/${releaseId}/confirm`, {
      method: "POST",
      body: JSON.stringify({ commit_hash: commitHash }),
    }),

  getCommitMessage: (releaseId: number) =>
    request(`/api/releases/${releaseId}/commit-message`),

  getGitInstructions: (releaseId: number) =>
    request(`/api/releases/${releaseId}/git-instructions`),

  // Compare
  compareReleases: (idA: number, idB: number) =>
    request(`/api/compare/${idA}/${idB}`),

  // History
  getReleaseHistory: (months = 6) =>
    request(`/api/history/releases?months=${months}`),

  getAuditLog: (limit = 50) =>
    request(`/api/history/audit?limit=${limit}`),

  // Statistics
  getStatisticsOverview: (months = 12) =>
    request(`/api/statistics/overview?months=${months}`),
  getStatisticsRulesOverTime: (months = 12) =>
    request(`/api/statistics/rules-over-time?months=${months}`),
  getStatisticsByFormat: (months = 12) =>
    request(`/api/statistics/by-format?months=${months}`),
  getStatisticsByType: (months = 12) =>
    request(`/api/statistics/by-type?months=${months}`),
  getStatisticsByStatus: (months = 12) =>
    request(`/api/statistics/by-status?months=${months}`),
  getStatisticsContributors: (months = 12, limit = 20) =>
    request(`/api/statistics/contributors?months=${months}&limit=${limit}`),

  // Confluence
  getConfluencePages: () => request("/api/confluence/pages"),
  searchConfluence: (q: string) =>
    request(`/api/confluence/search?q=${encodeURIComponent(q)}`),
  getConfluencePage: (pageId: string) =>
    request(`/api/confluence/page/${pageId}`),

  // Validation
  validateRule: (content: string) =>
    request("/api/validation/validate", {
      method: "POST",
      body: JSON.stringify({ content }),
    }),

  // VirusTotal
  submitRetrohunt: (content: string, corpus: string) =>
    request("/api/virustotal/retrohunt", {
      method: "POST",
      body: JSON.stringify({ content, corpus }),
    }),
  listRetrohuntJobs: () => request("/api/virustotal/retrohunt"),
  getRetrohuntJob: (jobId: string) =>
    request(`/api/virustotal/retrohunt/${jobId}`),
  getRetrohuntMatches: (jobId: string, tags?: string, cursor?: string) => {
    const params = new URLSearchParams();
    if (tags) params.set("tags", tags);
    if (cursor) params.set("cursor", cursor);
    const q = params.toString();
    return request(`/api/virustotal/retrohunt/${jobId}/matches${q ? `?${q}` : ""}`);
  },

  // Admin
  listEngines: () => request("/api/admin/engines"),
  createEngine: (data: { name: string; description?: string; supported_formats?: string[] }) =>
    request("/api/admin/engines", { method: "POST", body: JSON.stringify(data) }),
  listRepositories: () => request("/api/admin/repositories"),
  createRepository: (data: { name: string; url?: string; engine_id?: number; default_branch?: string }) =>
    request("/api/admin/repositories", { method: "POST", body: JSON.stringify(data) }),
};
