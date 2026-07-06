'use client';

import { useEffect, useState, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';

interface Story {
  id: string;
  headline: string;
  byline: string;
  category: string;
  priority: string;
  score: number;
  status: string;
  word_count: number;
}

interface PageComponent {
  id: string;
  component_type: string;
  ref_id: string | null;
  x: number;
  y: number;
  width: number;
  height: number;
  z_index: number;
  style: Record<string, unknown> | null;
}

interface Page {
  id: string;
  edition_id: string;
  page_number: number;
  status: string;
  components: PageComponent[];
  updated_at: string;
}

interface Edition {
  id: string;
  edition_date: string;
  city: string;
  status: string;
  total_pages: number;
}

export default function EditorPage() {
  const [palette, setPalette] = useState<Story[]>([]);
  const [editions, setEditions] = useState<Edition[]>([]);
  const [pages, setPages] = useState<Page[]>([]);
  const [selectedPage, setSelectedPage] = useState<Page | null>(null);
  const [loading, setLoading] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const [palRes, edRes, pgRes] = await Promise.all([
        fetch('/api/v1/palette/stories').then(r => r.ok ? r.json() : []).catch(() => []),
        fetch('/api/v1/pages/editions').then(r => r.ok ? r.json() : []).catch(() => []),
        fetch('/api/v1/pages').then(r => r.ok ? r.json() : []).catch(() => []),
      ]);
      setPalette(palRes);
      setEditions(edRes);
      setPages(pgRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadAll(); }, [loadAll]);

  const createEdition = async () => {
    setBusy(true); setMessage(null);
    try {
      const resp = await fetch('/api/v1/pages/editions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ city: 'Jaipur', total_pages: 1 }),
      });
      if (!resp.ok) throw new Error(await resp.text());
      const edition = await resp.json();
      setMessage(`Created edition: ${edition.city} ${edition.edition_date}`);
      await loadAll();
      // Auto-create page 1
      const pgResp = await fetch('/api/v1/pages/pages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ edition_id: edition.id, page_number: 1 }),
      });
      if (pgResp.ok) {
        const page = await pgResp.json();
        setSelectedPage(page);
        await loadAll();
      }
    } catch (e) {
      setMessage(`Error: ${e instanceof Error ? e.message : String(e)}`);
    } finally { setBusy(false); }
  };

  const placeStory = async (story: Story, slot: number) => {
    if (!selectedPage) return;
    setBusy(true); setMessage(null);
    // 3 placement slots matching broadsheet layout
    const placements = [
      { x: 60, y: 60, width: 700, height: 500, z: 0 },      // top-left lead
      { x: 800, y: 60, width: 700, height: 500, z: 1 },     // top-right
      { x: 60, y: 600, width: 1440, height: 400, z: 2 },    // bottom full-width
    ];
    const p = placements[slot];
    try {
      const resp = await fetch(`/api/v1/pages/pages/${selectedPage.id}/stories`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          story_id: story.id,
          x: p.x, y: p.y, width: p.width, height: p.height, z_index: p.z,
        }),
      });
      if (!resp.ok) throw new Error(await resp.text());
      const updated = await resp.json();
      setSelectedPage(updated);
      await loadAll();
      setMessage(`Placed "${story.headline.slice(0, 40)}" in slot ${slot + 1}`);
    } catch (e) {
      setMessage(`Error: ${e instanceof Error ? e.message : String(e)}`);
    } finally { setBusy(false); }
  };

  const runSolver = async () => {
    if (!selectedPage) return;
    setBusy(true); setMessage(null);
    try {
      const resp = await fetch('/api/v1/layout/solve', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ page_id: selectedPage.id, solver_timeout_ms: 3000 }),
      });
      if (!resp.ok) throw new Error(await resp.text());
      const result = await resp.json();
      setMessage(`Solver: ${result.solver_status} (${result.solver_runtime_ms}ms, ${result.components.length} components)`);
      await loadAll();
    } catch (e) {
      setMessage(`Error: ${e instanceof Error ? e.message : String(e)}`);
    } finally { setBusy(false); }
  };

  const finalisePage = async () => {
    if (!selectedPage) return;
    setBusy(true); setMessage(null);
    try {
      const resp = await fetch(`/api/v1/pages/${selectedPage.id}/finalise`, { method: 'POST' });
      if (!resp.ok) throw new Error(await resp.text());
      const page = await resp.json();
      setSelectedPage(page);
      await loadAll();
      setMessage(`Page ${page.page_number} finalised! Ready for PDF export.`);
    } catch (e) {
      setMessage(`Error: ${e instanceof Error ? e.message : String(e)}`);
    } finally { setBusy(false); }
  };

  const exportPdf = async () => {
    if (!selectedPage) return;
    setBusy(true); setMessage(null);
    try {
      const resp = await fetch(`/api/v1/export/pages/${selectedPage.id}/pdf`, { method: 'POST' });
      if (!resp.ok) throw new Error(await resp.text());
      const result = await resp.json();
      setMessage(`PDF generated! Preflight: ${result.preflight_report.passed ? 'Passed' : 'Failed'}`);
      await loadAll();
    } catch (e) {
      setMessage(`Error: ${e instanceof Error ? e.message : String(e)}`);
    } finally { setBusy(false); }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Page Editor</h1>
        <p className="text-muted-foreground">
          Full workflow: create edition → place stories → run solver → finalise → export PDF.
        </p>
      </div>

      {message && (
        <div className="rounded-md border border-blue-300 bg-blue-50 p-3 text-sm text-blue-700">
          {message}
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>1. Editions ({editions.length})</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <Button onClick={createEdition} disabled={busy}>
              Create New Edition (Jaipur, today)
            </Button>
            <div className="space-y-1">
              {editions.map((e) => (
                <div key={e.id} className="flex items-center justify-between rounded border p-2 text-sm">
                  <span>{e.city} - {e.edition_date}</span>
                  <Badge variant="outline">{e.status}</Badge>
                </div>
              ))}
              {editions.length === 0 && (
                <p className="text-xs text-muted-foreground">No editions yet. Create one to get started.</p>
              )}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>2. Pages ({pages.length})</CardTitle>
          </CardHeader>
          <CardContent className="space-y-1">
            {pages.map((p) => (
              <button
                key={p.id}
                onClick={() => setSelectedPage(p)}
                className={`block w-full text-left rounded-md border p-2 text-sm hover:bg-accent ${
                  selectedPage?.id === p.id ? 'border-primary bg-primary/5' : ''
                }`}
              >
                <div className="flex items-center justify-between">
                  <span>Page #{p.page_number}</span>
                  <Badge variant={
                    p.status === 'exported' ? 'default' :
                    p.status === 'finalised' ? 'secondary' : 'outline'
                  }>
                    {p.status}
                  </Badge>
                </div>
                <div className="text-xs text-muted-foreground mt-1">
                  {p.components.length} components
                </div>
              </button>
            ))}
            {pages.length === 0 && (
              <p className="text-xs text-muted-foreground">No pages yet. Create an edition first.</p>
            )}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>3. Editorial Palette - Click to place on page</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : palette.length === 0 ? (
            <p className="text-muted-foreground">
              No submitted stories. Go to <a href="/reporter" className="underline">Reporter</a> to submit one.
            </p>
          ) : (
            <div className="space-y-2">
              {palette.map((s) => (
                <div key={s.id} className="flex items-center justify-between rounded-md border p-2">
                  <div className="flex-1">
                    <div className="font-medium text-sm">{s.headline}</div>
                    <div className="text-xs text-muted-foreground">
                      by {s.byline} - {s.category} - score {s.score}
                    </div>
                  </div>
                  <div className="flex gap-1">
                    <Button size="sm" variant="outline" disabled={busy || !selectedPage}
                      onClick={() => placeStory(s, 0)}>Slot 1</Button>
                    <Button size="sm" variant="outline" disabled={busy || !selectedPage}
                      onClick={() => placeStory(s, 1)}>Slot 2</Button>
                    <Button size="sm" variant="outline" disabled={busy || !selectedPage}
                      onClick={() => placeStory(s, 2)}>Slot 3</Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {selectedPage && (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>
                Page #{selectedPage.page_number} ({selectedPage.status})
              </CardTitle>
              <div className="flex gap-2">
                <Button size="sm" variant="outline" onClick={runSolver} disabled={busy}>
                  Run Solver
                </Button>
                <Button size="sm" variant="secondary" onClick={finalisePage} disabled={busy}>
                  Finalise
                </Button>
                <Button size="sm" onClick={exportPdf} disabled={busy || selectedPage.status !== 'finalised'}>
                  Export PDF
                </Button>
                {selectedPage.status === 'exported' && (
                  <a href={`/api/v1/export/pages/${selectedPage.id}/pdf/file`} target="_blank" rel="noopener noreferrer">
                    <Button size="sm" className="bg-green-600 hover:bg-green-700">
                      View PDF
                    </Button>
                  </a>
                )}
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-sm text-muted-foreground mb-3">
              {selectedPage.components.length} components placed
            </div>
            <PageCanvas page={selectedPage} />
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function PageCanvas({ page }: { page: Page }) {
  const SCALE = 0.4;
  const WIDTH = 1644 * SCALE;
  const HEIGHT = 1077 * SCALE;

  return (
    <div
      className="relative bg-white border-2 border-gray-300 mx-auto"
      style={{ width: WIDTH, height: HEIGHT }}
    >
      <div
        className="absolute border border-dashed border-blue-300 pointer-events-none"
        style={{
          left: 28 * SCALE, top: 28 * SCALE,
          width: (1644 - 56) * SCALE, height: (1077 - 56) * SCALE,
        }}
      />
      {page.components.map((comp) => (
        <div
          key={comp.id}
          className={`absolute border text-[8px] flex items-center justify-center overflow-hidden ${
            comp.component_type === 'ad' ? 'bg-yellow-100 border-yellow-500' :
            comp.component_type === 'image' ? 'bg-blue-100 border-blue-500' :
            'bg-gray-100 border-gray-500'
          }`}
          style={{
            left: comp.x * SCALE, top: comp.y * SCALE,
            width: comp.width * SCALE, height: comp.height * SCALE,
            zIndex: comp.z_index,
          }}
        >
          {comp.component_type}
        </div>
      ))}
    </div>
  );
}
