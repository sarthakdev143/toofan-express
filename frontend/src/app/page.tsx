'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { api } from '@/lib/api';

interface Overview {
  date: string;
  editions_today: number;
  pages_finalised: number;
  pages_exported: number;
  stories_submitted: number;
  stories_pending_review: number;
  timestamp: string;
}

export default function DashboardPage() {
  const [overview, setOverview] = useState<Overview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchOverview = async () => {
      try {
        const data = await api.dashboard.overview();
        setOverview(data as Overview);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load dashboard');
      } finally {
        setLoading(false);
      }
    };
    fetchOverview();
    const interval = setInterval(fetchOverview, 5000);
    return () => clearInterval(interval);
  }, []);

  if (loading) return <div className="text-muted-foreground">Loading dashboard...</div>;
  if (error) return <div className="text-destructive">Error: {error}</div>;

  const stats = [
    { label: 'Editions Today', value: overview?.editions_today ?? 0, badge: null },
    { label: 'Pages Finalised', value: overview?.pages_finalised ?? 0, badge: 'secondary' as const },
    { label: 'Pages Exported', value: overview?.pages_exported ?? 0, badge: 'default' as const },
    { label: 'Stories Submitted', value: overview?.stories_submitted ?? 0, badge: null },
    { label: 'Stories Pending Review', value: overview?.stories_pending_review ?? 0, badge: 'destructive' as const },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Production Dashboard</h1>
        <p className="text-muted-foreground">
          Real-time overview of {overview?.date ?? 'today'}&apos;s production pipeline.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3 lg:grid-cols-5">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {stat.label}
              </CardTitle>
              {stat.badge && <Badge variant={stat.badge}>live</Badge>}
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">{stat.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Pipeline Stages</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4 text-sm">
            <Stage name="Intake" active />
            <Arrow />
            <Stage name="Scoring" active />
            <Arrow />
            <Stage name="Layout" active />
            <Arrow />
            <Stage name="Editorial Review" />
            <Arrow />
            <Stage name="PDF Export" />
            <Arrow />
            <Stage name="Hotfolder" />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Recent Alerts</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No active alerts. Last updated {overview?.timestamp ?? '-'}</p>
        </CardContent>
      </Card>
    </div>
  );
}

function Stage({ name, active }: { name: string; active?: boolean }) {
  return (
    <div
      className={`rounded-md border px-3 py-1.5 text-xs font-medium ${
        active ? 'border-primary bg-primary/10 text-primary' : 'border-border text-muted-foreground'
      }`}
    >
      {name}
    </div>
  );
}

function Arrow() {
  return <div className="text-muted-foreground">{'->'}</div>;
}
