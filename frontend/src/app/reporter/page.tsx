'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { api, type Story } from '@/lib/api';

const PRIORITIES = ['breaking', 'urgent', 'standard', 'filler'] as const;
const CATEGORIES = ['politics', 'business', 'sports', 'city', 'national', 'entertainment'] as const;

export default function ReporterPage() {
  const [stories, setStories] = useState<Story[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    headline: '',
    byline: '',
    content: '',
    category: 'politics' as string,
    priority: 'standard' as string,
  });

  useEffect(() => {
    loadStories();
  }, []);

  const loadStories = async () => {
    try {
      const data = await api.stories.list();
      setStories(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const created = await api.stories.create(formData);
      await api.stories.submit(created.id);
      setFormData({ headline: '', byline: '', content: '', category: 'politics', priority: 'standard' });
      setShowForm(false);
      await loadStories();
    } catch (e) {
      alert('Failed to submit story: ' + (e instanceof Error ? e.message : String(e)));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Reporter Dashboard</h1>
          <p className="text-muted-foreground">Submit stories and track their status.</p>
        </div>
        <Button onClick={() => setShowForm(!showForm)}>
          {showForm ? 'Cancel' : 'New Story'}
        </Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>Submit New Story</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="text-sm font-medium">Headline</label>
                <Input
                  value={formData.headline}
                  onChange={(e) => setFormData({ ...formData, headline: e.target.value })}
                  required
                  maxLength={255}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-sm font-medium">Byline</label>
                  <Input
                    value={formData.byline}
                    onChange={(e) => setFormData({ ...formData, byline: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">Category</label>
                  <select
                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                    value={formData.category}
                    onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                  >
                    {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
              </div>
              <div>
                <label className="text-sm font-medium">Priority</label>
                <select
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={formData.priority}
                  onChange={(e) => setFormData({ ...formData, priority: e.target.value })}
                >
                  {PRIORITIES.map((p) => <option key={p} value={p}>{p}</option>)}
                </select>
              </div>
              <div>
                <label className="text-sm font-medium">Content</label>
                <textarea
                  className="flex min-h-[200px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
                  value={formData.content}
                  onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                  required
                />
              </div>
              <Button type="submit">Submit Story</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader><CardTitle>My Stories ({stories.length})</CardTitle></CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : stories.length === 0 ? (
            <p className="text-muted-foreground">No stories submitted yet.</p>
          ) : (
            <div className="space-y-2">
              {stories.map((story) => (
                <div key={story.id} className="flex items-center justify-between rounded-md border p-3">
                  <div>
                    <div className="font-medium">{story.headline}</div>
                    <div className="text-xs text-muted-foreground">
                      by {story.byline} - {story.category} - {story.word_count} words
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={story.priority === 'breaking' ? 'destructive' : 'secondary'}>
                      {story.priority}
                    </Badge>
                    <Badge variant="outline">{story.status}</Badge>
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
