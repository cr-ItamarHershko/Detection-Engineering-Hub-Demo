"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import { Alert, AlertDescription } from "@/components/ui/alert";

interface ConfluencePage {
  id: string;
  title: string;
  space: string;
  snippet?: string;
  category?: string;
}

interface ConfluencePagesResponse {
  configured: boolean;
  categories: Array<{ id: string; label: string }>;
  pages: ConfluencePage[];
}

interface SearchResult {
  id: string;
  title: string;
  space: string;
  snippet: string;
}

interface PageContentResponse {
  configured: boolean;
  title: string;
  content: string;
  url: string;
}

export default function ConfluencePage() {
  const [pagesData, setPagesData] = useState<ConfluencePagesResponse | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SearchResult[] | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [selectedPage, setSelectedPage] = useState<PageContentResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .getConfluencePages()
      .then((data) => setPagesData(data as ConfluencePagesResponse))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const handleSearch = () => {
    if (!searchQuery.trim()) return;
    setSearching(true);
    setSelectedPage(null);
    api
      .searchConfluence(searchQuery)
      .then((data) => {
        setSearchResults((data as { results?: SearchResult[] }).results || []);
      })
      .catch((e) => setError(e.message))
      .finally(() => setSearching(false));
  };

  const handleSelectPage = (pageId: string) => {
    setSelectedPage(null);
    api
      .getConfluencePage(pageId)
      .then((data) => setSelectedPage(data as PageContentResponse))
      .catch((e) => setError(e.message));
  };

  if (loading) {
    return (
      <div className="flex min-h-[40vh] items-center justify-center">
        <p className="text-slate-500">Loading...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Knowledge Base</h1>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {pagesData && !pagesData.configured && (
        <Alert>
          <AlertDescription>
            Confluence is not configured. To connect, set CONFLUENCE_BASE_URL, CONFLUENCE_API_TOKEN,
            and CONFLUENCE_USER_EMAIL in your backend environment (e.g. .env). Restart the backend
            after updating.
          </AlertDescription>
        </Alert>
      )}

      <div className="flex flex-col gap-6 lg:flex-row">
        <aside className="flex flex-wrap gap-2 lg:w-48 lg:flex-col lg:flex-nowrap">
          {pagesData?.categories.map((cat) => (
            <Button
              key={cat.id}
              variant={selectedCategory === cat.label ? "default" : "outline"}
              size="sm"
              className="justify-start"
              onClick={() => {
                setSelectedCategory(cat.label);
                setSearchResults(null);
                setSelectedPage(null);
              }}
            >
              {cat.label}
            </Button>
          ))}
        </aside>

        <div className="flex-1 space-y-4">
          <div className="flex gap-2">
            <Input
              placeholder="Search Confluence..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSearch()}
              className="max-w-md"
            />
            <Button onClick={handleSearch} disabled={searching}>
              {searching ? "Searching..." : "Search"}
            </Button>
          </div>

          {searchResults !== null && (
            <Card>
              <CardHeader>
                <CardTitle>Search Results</CardTitle>
              </CardHeader>
              <CardContent>
                {searchResults.length === 0 ? (
                  <p className="text-slate-500">No results found.</p>
                ) : (
                  <ul className="space-y-2">
                    {searchResults.map((r) => (
                      <li
                        key={r.id}
                        className="cursor-pointer rounded-md border p-3 transition-colors hover:bg-slate-50"
                        onClick={() => handleSelectPage(r.id)}
                      >
                        <div className="font-medium">{r.title}</div>
                        <div className="text-xs text-slate-500">{r.space}</div>
                        {r.snippet && (
                          <div className="mt-1 line-clamp-2 text-sm text-slate-600">
                            {r.snippet}
                          </div>
                        )}
                      </li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>
          )}

          {pagesData?.pages && pagesData.pages.length > 0 && !searchResults && !selectedPage && (
            <Card>
              <CardHeader>
                <CardTitle>
                  {selectedCategory ? `Pages: ${selectedCategory}` : "Preset Pages"}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {pagesData.pages
                    .filter((p) => !selectedCategory || p.category === selectedCategory)
                    .map((p) => (
                    <li
                      key={p.id}
                      className="cursor-pointer rounded-md border p-3 transition-colors hover:bg-slate-50"
                      onClick={() => handleSelectPage(p.id)}
                    >
                      <div className="font-medium">{p.title}</div>
                      <div className="text-xs text-slate-500">
                        {p.space} {p.category && `• ${p.category}`}
                      </div>
                    </li>
                    ))}
                </ul>
              </CardContent>
            </Card>
          )}

          {selectedPage && (
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle>{selectedPage.title}</CardTitle>
                {selectedPage.url && (
                  <a href={selectedPage.url} target="_blank" rel="noopener noreferrer">
                    <Button variant="outline" size="sm">Open in Confluence</Button>
                  </a>
                )}
              </CardHeader>
              <CardContent>
                <div className="whitespace-pre-wrap rounded-md bg-slate-50 p-4 font-mono text-sm">
                  {selectedPage.content || "No content available."}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
