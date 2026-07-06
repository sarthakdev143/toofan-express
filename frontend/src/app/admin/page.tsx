'use client';

import { useEffect, useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';

interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: string[];
  last_login_at: string | null;
}

interface AuditLog {
  id: string;
  user_id: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  ip_address: string | null;
  created_at: string;
  trace_id: string | null;
}

export default function AdminPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);

  useEffect(() => {
    loadUsers();
    loadAuditLogs();
  }, []);

  const loadUsers = async () => {
    try {
      const resp = await fetch('/api/v1/users');
      if (resp.ok) setUsers(await resp.json());
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  };

  const loadAuditLogs = async () => {
    try {
      const resp = await fetch('/api/v1/audit?limit=20');
      if (resp.ok) setAuditLogs(await resp.json());
    } catch (e) { console.error(e); }
  };

  if (loading) return <div className="text-muted-foreground">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Admin Panel</h1>
          <p className="text-muted-foreground">User management, RBAC, and audit logs.</p>
        </div>
        <Button onClick={() => setShowCreateForm(!showCreateForm)}>
          {showCreateForm ? 'Cancel' : 'Create User'}
        </Button>
      </div>

      {showCreateForm && <CreateUserForm onCreated={() => { loadUsers(); setShowCreateForm(false); }} />}

      <Card>
        <CardHeader><CardTitle>Users ({users.length})</CardTitle></CardHeader>
        <CardContent>
          {users.length === 0 ? (
            <p className="text-muted-foreground">No users yet. Create the first admin user.</p>
          ) : (
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b text-left">
                  <th className="py-2">Email</th>
                  <th>Name</th>
                  <th>Roles</th>
                  <th>Status</th>
                  <th>Last Login</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id} className="border-b">
                    <td className="py-2">{u.email}</td>
                    <td>{u.full_name}</td>
                    <td>
                      <div className="flex gap-1">
                        {(u.roles || []).map((r) => (
                          <Badge key={r} variant="secondary">{r}</Badge>
                        ))}
                      </div>
                    </td>
                    <td>{u.is_active ? <Badge>active</Badge> : <Badge variant="destructive">disabled</Badge>}</td>
                    <td className="text-muted-foreground">{u.last_login_at || 'never'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Recent Audit Logs ({auditLogs.length})</CardTitle></CardHeader>
        <CardContent>
          {auditLogs.length === 0 ? (
            <p className="text-muted-foreground">No audit logs yet.</p>
          ) : (
            <div className="space-y-1 text-xs">
              {auditLogs.map((log) => (
                <div key={log.id} className="flex items-center justify-between rounded border p-2">
                  <span>
                    <Badge variant="outline">{log.action}</Badge>{' '}
                    <span className="text-muted-foreground">{log.resource_type}</span>{' '}
                    {log.resource_id && <span className="text-muted-foreground">({log.resource_id})</span>}
                  </span>
                  <span className="text-muted-foreground">{log.created_at}</span>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function CreateUserForm({ onCreated }: { onCreated: () => void }) {
  const [email, setEmail] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('reporter');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const resp = await fetch('/api/v1/users', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, full_name: fullName, password, roles: [role] }),
    });
    if (resp.ok) onCreated();
    else alert('Failed: ' + (await resp.text()));
  };

  return (
    <Card>
      <CardHeader><CardTitle>Create User</CardTitle></CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-3 max-w-md">
          <Input placeholder="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <Input placeholder="Full Name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
          <Input placeholder="Password (min 8 chars)" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} />
          <select
            className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            value={role}
            onChange={(e) => setRole(e.target.value)}
          >
            <option value="admin">Admin</option>
            <option value="editor">Editor</option>
            <option value="reporter">Reporter</option>
            <option value="operator">Operator</option>
            <option value="viewer">Viewer</option>
          </select>
          <Button type="submit">Create User</Button>
        </form>
      </CardContent>
    </Card>
  );
}
