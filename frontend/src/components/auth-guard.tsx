"use client";

import { useEffect } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useAuth, type UserRole } from "@/lib/auth";

const PUBLIC_PATHS = ["/login"];

/** Role requirements per route prefix */
const ROUTE_ROLES: Record<string, UserRole[]> = {
  "/upload": ["researcher", "release_manager", "admin"],
  "/admin": ["admin"],
  "/virustotal": ["researcher", "release_manager", "admin"],
};

export function AuthGuard({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (loading) return;

    if (!user && !PUBLIC_PATHS.includes(pathname)) {
      router.replace("/login");
      return;
    }

    if (user && pathname === "/login") {
      router.replace("/");
      return;
    }

    // Check route-level role requirements
    if (user) {
      for (const [prefix, roles] of Object.entries(ROUTE_ROLES)) {
        if (pathname.startsWith(prefix) && !roles.includes(user.role)) {
          router.replace("/");
          return;
        }
      }
    }
  }, [user, loading, pathname, router]);

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <p className="text-slate-500">Loading...</p>
      </div>
    );
  }

  if (!user && !PUBLIC_PATHS.includes(pathname)) {
    return null; // Will redirect
  }

  return <>{children}</>;
}
