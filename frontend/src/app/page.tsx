'use client';

import { useEffect, useState, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';

interface Overview {
  date: string;
  editions_today: number;
  pages_finalised: number;
  pages_exported: number;
  stories_submitted: number;
  stories_pending_review: number;
  timestamp: string;
}

interface GenerateResult {
  status: string;
  edition_id: string;
  page_id: string;
  pdf_path: string;
  stories_submitted: number;
  solver_status: string;
  preflight_passed: boolean;
  steps: { step: string; status: string; [key: string]: unknown }[];
}

export default function DashboardPage() {
  const [overview, setOverview] = useState<Overview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [generating, setGenerating] = useState(false);
  const [generateResult, setGenerateResult] = useState<GenerateResult | null>(null);
  const [generateError, setGenerateError] = useState<string | null>(null);

  const fetchOverview = useCallback(async () => {
    try {
      const resp = await fetch('/api/v1/dashboard/overview');
      if (resp.ok) {
        setOverview(await resp.json());
      } else {
        // Dashboard service may not have data, use defaults
        setOverview({
          date: new Date().toISOString().split('T')[0],
          editions_today: 0,
          pages_finalised: 0,
          pages_exported: 0,
          stories_submitted: 0,
          stories_pending_review: 0,
          timestamp: new Date().toISOString(),
        });
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load dashboard');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchOverview();
    const interval = setInterval(fetchOverview, 10000);
    return () => clearInterval(interval);
  }, [fetchOverview]);

  const handleGenerate = async () => {
    setGenerating(true);
    setGenerateError(null);
    setGenerateResult(null);
    try {
      const resp = await fetch('/api/v1/orchestrator/generate-newspaper', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ city: 'Jaipur', page_count: 1 }),
      });
      if (!resp.ok) {
        const err = await resp.json().catch(() => ({ detail: resp.statusText }));
        throw new Error(err.detail || `HTTP ${resp.status}`);
      }
      const result = await resp.json();
      setGenerateResult(result);
      // Refresh overview
      setTimeout(fetchOverview, 1000);
    } catch (e) {
      setGenerateError(e instanceof Error ? e.message : 'Generation failed');
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <div className="text-muted-foreground">Loading dashboard...</div>;

  const stats = [
    { label: 'Editions Today', value: overview?.editions_today ?? 0 },
    { label: 'Pages Finalised', value: overview?.pages_finalised ?? 0 },
    { label: 'Pages Exported', value: overview?.pages_exported ?? 0 },
    { label: 'Stories Submitted', value: overview?.stories_submitted ?? 0 },
    { label: 'Stories Pending Review', value: overview?.stories_pending_review ?? 0 },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Production Dashboard</h1>
          <p className="text-muted-foreground">
            Real-time overview of {overview?.date ?? 'today'}&apos;s production pipeline.
          </p>
        </div>
        <Button
          onClick={handleGenerate}
          disabled={generating}
          size="lg"
          className="bg-green-600 hover:bg-green-700"
        >
          {generating ? 'Generating...' : 'Generate Newspaper PDF'}
        </Button>
      </div>

      {error && (
        <Card className="border-red-300">
          <CardContent className="pt-6 text-sm text-red-600">Error: {error}</CardContent>
        </Card>
      )}

      {generateError && (
        <Card className="border-red-300 bg-red-50">
          <CardHeader><CardTitle className="text-red-700">Generation Failed</CardTitle></CardHeader>
          <CardContent className="text-sm text-red-600">{generateError}</CardContent>
        </Card>
      )}

      {generateResult && (
        <Card className="border-green-300 bg-green-50">
          <CardHeader>
            <CardTitle className="text-green-700">Newspaper Generated Successfully</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
              <div>
                <div className="text-muted-foreground">Stories Submitted</div>
                <div className="font-bold">{generateResult.stories_submitted}</div>
              </div>
              <div>
                <div className="text-muted-foreground">Solver Status</div>
                <Badge variant={generateResult.solver_status === 'ok' ? 'default' : 'secondary'}>
                  {generateResult.solver_status}
                </Badge>
              </div>
              <div>
                <div className="text-muted-foreground">Preflight</div>
                <Badge variant={generateResult.preflight_passed ? 'default' : 'destructive'}>
                  {generateResult.preflight_passed ? 'Passed' : 'Failed'}
                </Badge>
              </div>
              <div>
                <div className="text-muted-foreground">Page ID</div>
                <div className="font-mono text-xs">{generateResult.page_id.slice(0, 8)}...</div>
              </div>
            </div>
            <div className="space-y-1">
              <div className="text-sm font-medium">Pipeline Steps:</div>
              {generateResult.steps.map((step, i) => (
                <div key={i} className="flex items-center gap-2 text-xs">
                  <span className="text-green-600">✓</span>
                  <span className="font-mono">{step.step}</span>
                  <span className="text-muted-foreground">- {String(step.status)}</span>
                </div>
              ))}
            </div>
            <div className="flex gap-2 pt-2">
              <a
                href={`/api/v1/export/pages/${generateResult.page_id}/pdf/file`}
                target="_blank"
                rel="noopener noreferrer"
              >
                <Button>View / Download PDF</Button>
              </a>
              <Button
                variant="outline"
                onClick={() => navigator.clipboard.writeText(generateResult.page_id)}
              >
                Copy Page ID
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      <div className="grid gap-4 md:grid-cols-3 lg:grid-cols-5">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {stat.label}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">{stat.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Pipeline Stages</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap items-center gap-2 text-sm">
              <Stage name="Intake (M1)" active />
              <Arrow />
              <Stage name="Palette (M2)" active />
              <Arrow />
              <Stage name="Layout (M3)" active />
              <Arrow />
              <Stage name="Editor (M4)" active />
              <Arrow />
              <Stage name="PDF (M5)" active />
              <Arrow />
              <Stage name="Routing (M6)" />
            </div>
            <div className="mt-4 text-xs text-muted-foreground">
              10 microservices running. Click &quot;Generate Newspaper PDF&quot; to run the full pipeline.
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <a href="/reporter" className="block">
              <Button variant="outline" className="w-full justify-start">
                Submit a new story (Reporter)
              </Button>
            </a>
            <a href="/palette" className="block">
              <Button variant="outline" className="w-full justify-start">
                View editorial palette
              </Button>
            </a>
            <a href="/editor" className="block">
              <Button variant="outline" className="w-full justify-start">
                Open page editor
              </Button>
            </a>
            <a href="/admin" className="block">
              <Button variant="outline" className="w-full justify-start">
                Admin panel
              </Button>
            </a>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function Stage({ name, active }: { name: string; active?: boolean }) {
  return (
    <div
      className={`rounded-md border px-3 py-1.5 text-xs font-medium ${
        active ? 'border-green-500 bg-green-50 text-green-700' : 'border-border text-muted-foreground'
      }`}
    >
      {name}
    </div>
  );
}

function Arrow() {
  return <div className="text-muted-foreground">→</div>;
}
