'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { api, type Story } from '@/lib/api';

export default function PalettePage() {
  const [stories, setStories] = useState<Story[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('');

  useEffect(() => {
    loadStories();
    const interval = setInterval(loadStories, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadStories = async () => {
    try {
      const data = await api.palette.list(filter ? { category: filter } : undefined);
      setStories(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleRescore = async (id: string) => {
    try {
      await api.palette.rescore(id);
      await loadStories();
    } catch (e) {
      alert('Failed to rescore: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  const handleAssign = async (id: string) => {
    const pageId = prompt('Enter page ID to assign this story to:');
    if (!pageId) return;
    try {
      await api.palette.assign(id, pageId);
      await loadStories();
    } catch (e) {
      alert('Failed to assign: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  const categories = ['all', 'politics', 'business', 'sports', 'city', 'national', 'entertainment'];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Editorial Palette</h1>
        <p className="text-muted-foreground">
          Prioritise submitted stories and assign them to pages. Sorted by score (descending).
        </p>
      </div>

      <div className="flex items-center gap-2">
        {categories.map((c) => (
          <Button
            key={c}
            variant={filter === (c === 'all' ? '' : c) ? 'default' : 'outline'}
            size="sm"
            onClick={() => { setFilter(c === 'all' ? '' : c); }}
          >
            {c}
          </Button>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Story Palette ({stories.length})</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : stories.length === 0 ? (
            <p className="text-muted-foreground">No submitted stories match the filter.</p>
          ) : (
            <div className="space-y-2">
              {stories.map((story, idx) => (
                <div
                  key={story.id}
                  className="flex items-center justify-between rounded-md border p-4 hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-start gap-4 flex-1">
                    <div className="text-2xl font-bold text-muted-foreground w-8">#{idx + 1}</div>
                    <div className="flex-1">
                      <div className="font-medium">{story.headline}</div>
                      <div className="text-sm text-muted-foreground">
                        by {story.byline} - {story.category} - {story.word_count} words
                      </div>
                      {story.summary && (
                        <div className="text-xs text-muted-foreground mt-1">{story.summary}</div>
                      )}
                    </div>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <div className="flex items-center gap-2">
                      <Badge variant={story.priority === 'breaking' ? 'destructive' : story.priority === 'urgent' ? 'default' : 'secondary'}>
                        {story.priority}
                      </Badge>
                      <Badge variant="outline">Score: {story.score}</Badge>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button size="sm" variant="outline" onClick={() => handleRescore(story.id)}>
                        Rescore
                      </Button>
                      <Button size="sm" onClick={() => handleAssign(story.id)}>
                        Assign to Page
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
