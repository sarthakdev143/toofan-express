'use client';

import { useAuthStore } from '@/stores/auth-store';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

export function ProtectedRoute({
  children,
  roles,
}: {
  children: React.ReactNode;
  roles?: string[];
}) {
  const { user, hasRole } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (!user) {
      router.push('/login');
      return;
    }
    if (roles && !roles.some((r) => hasRole(r))) {
      router.push('/');
    }
  }, [user, roles, hasRole, router]);

  if (!user) return <div className="text-muted-foreground">Redirecting...</div>;
  if (roles && !roles.some((r) => hasRole(r))) {
    return <div className="text-destructive">Access denied. Required role: {roles.join(' or ')}</div>;
  }
  return <>{children}</>;
}
