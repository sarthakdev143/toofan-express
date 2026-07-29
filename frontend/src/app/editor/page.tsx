'use client';

import { useEffect, useState, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { api, type Page, type PageComponent } from '@/lib/api';

export default function EditorPage() {
  const [pages, setPages] = useState<Page[]>([]);
  const [selectedPage, setSelectedPage] = useState<Page | null>(null);
  const [pageIdInput, setPageIdInput] = useState('');
  const [editorId] = useState('editor-001');
  const [lockToken, setLockToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadPages();
  }, []);

  const loadPages = async () => {
    try {
      const data = await api.pages.list();
      setPages(data);
    } catch (e) {
      console.error(e);
    }
  };

  const loadPage = async (id: string) => {
    setLoading(true);
    try {
      const page = await api.pages.get(id);
      setSelectedPage(page);
    } catch (e) {
      alert('Failed to load page: ' + (e instanceof Error ? e.message : String(e)));
    } finally {
      setLoading(false);
    }
  };

  const acquireLock = async () => {
    if (!selectedPage) return;
    try {
      const result = await api.pages.acquireLock(selectedPage.id, editorId);
      setLockToken(result.token);
    } catch (e) {
      alert('Failed to acquire lock: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  const releaseLock = async () => {
    if (!selectedPage || !lockToken) return;
    try {
      await api.pages.releaseLock(selectedPage.id, editorId, lockToken);
      setLockToken(null);
    } catch (e) {
      alert('Failed to release lock: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  const finalisePage = async () => {
    if (!selectedPage) return;
    try {
      await api.pages.finalise(selectedPage.id);
      await loadPage(selectedPage.id);
      alert('Page finalised! Ready for PDF export.');
    } catch (e) {
      alert('Failed to finalise: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  const exportPdf = async () => {
    if (!selectedPage) return;
    try {
      const result = await api.export.pdf(selectedPage.id);
      alert('PDF exported to: ' + (result as { pdf_path: string }).pdf_path);
    } catch (e) {
      alert('Failed to export PDF: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  const handleComponentDrag = useCallback(
    async (component: PageComponent, newX: number, newY: number) => {
      if (!selectedPage || !lockToken) return;
      try {
        await api.pages.updateComponent(
          selectedPage.id,
          component.id,
          { ...component, x: newX, y: newY },
          editorId,
          lockToken
        );
      } catch (e) {
        console.error('Drag update failed:', e);
      }
    },
    [selectedPage, lockToken, editorId]
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Page Editor</h1>
        <p className="text-muted-foreground">
          Drag-and-drop page canvas with live preview and distributed locking.
        </p>
      </div>

      <Card>
        <CardHeader><CardTitle>Pages</CardTitle></CardHeader>
        <CardContent>
          <div className="flex items-center gap-2 mb-4">
            <Input
              placeholder="Enter page ID to load"
              value={pageIdInput}
              onChange={(e) => setPageIdInput(e.target.value)}
              className="max-w-md"
            />
            <Button onClick={() => loadPage(pageIdInput)} disabled={!pageIdInput || loading}>
              Load Page
            </Button>
          </div>

          {pages.length > 0 && (
            <div className="space-y-1">
              {pages.slice(0, 10).map((p) => (
                <button
                  key={p.id}
                  onClick={() => { setSelectedPage(p); setPageIdInput(p.id); }}
                  className="block w-full text-left rounded-md border p-2 hover:bg-accent"
                >
                  Page #{p.page_number} - {p.status} - {p.components.length} components
                </button>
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
              <div className="flex items-center gap-2">
                {lockToken ? (
                  <>
                    <Badge variant="default">Locked by you</Badge>
                    <Button size="sm" variant="outline" onClick={releaseLock}>Release Lock</Button>
                  </>
                ) : (
                  <Button size="sm" onClick={acquireLock}>Acquire Lock</Button>
                )}
                <Button size="sm" variant="outline" onClick={finalisePage}>Finalise</Button>
                <Button size="sm" variant="secondary" onClick={exportPdf}>Export PDF</Button>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <PageCanvas
              page={selectedPage}
              editable={!!lockToken}
              onComponentDrag={handleComponentDrag}
            />
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function PageCanvas({
  page,
  editable,
  onComponentDrag,
}: {
  page: Page;
  editable: boolean;
  onComponentDrag: (component: PageComponent, x: number, y: number) => void;
}) {
  // 580mm x 380mm @ ~1.5pt per pixel = 870 x 570 (scaled for screen)
  const SCALE = 0.5;
  const WIDTH = 1644 * SCALE;
  const HEIGHT = 1077 * SCALE;

  const [dragging, setDragging] = useState<{ id: string; offsetX: number; offsetY: number } | null>(null);

  const handleMouseDown = (e: React.MouseEvent, comp: PageComponent) => {
    if (!editable) return;
    const rect = e.currentTarget.parentElement!.getBoundingClientRect();
    const offsetX = e.clientX - rect.left - comp.x * SCALE;
    const offsetY = e.clientY - rect.top - comp.y * SCALE;
    setDragging({ id: comp.id, offsetX, offsetY });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!dragging) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const x = (e.clientX - rect.left - dragging.offsetX) / SCALE;
    const y = (e.clientY - rect.top - dragging.offsetY) / SCALE;
    const comp = page.components.find((c) => c.id === dragging.id);
    if (comp) onComponentDrag(comp, Math.max(0, x), Math.max(0, y));
  };

  const handleMouseUp = () => setDragging(null);

  return (
    <div
      className="relative bg-white border-2 border-gray-300 mx-auto"
      style={{ width: WIDTH, height: HEIGHT }}
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseUp}
    >
      {/* Safety margin outline */}
      <div
        className="absolute border border-dashed border-blue-300 pointer-events-none"
        style={{
          left: 28 * SCALE,
          top: 28 * SCALE,
          width: (1644 - 56) * SCALE,
          height: (1077 - 56) * SCALE,
        }}
      />
      {page.components.map((comp) => (
        <div
          key={comp.id}
          className={`absolute border ${
            comp.component_type === 'ad' ? 'bg-yellow-100 border-yellow-500' :
            comp.component_type === 'image' ? 'bg-blue-100 border-blue-500' :
            'bg-gray-100 border-gray-500'
          } ${editable ? 'cursor-move' : 'cursor-default'} text-xs flex items-center justify-center`}
          style={{
            left: comp.x * SCALE,
            top: comp.y * SCALE,
            width: comp.width * SCALE,
            height: comp.height * SCALE,
            zIndex: comp.z_index,
          }}
          onMouseDown={(e) => handleMouseDown(e, comp)}
        >
          {comp.component_type} {comp.ref_id?.slice(-4)}
        </div>
      ))}
    </div>
  );
}
