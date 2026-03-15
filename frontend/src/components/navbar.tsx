"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { useAuth } from "@/lib/auth";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const navItems = [
  { href: "/", label: "Dashboard", roles: null },
  { href: "/statistics", label: "Statistics", roles: null },
  { href: "/upload", label: "New Release", roles: ["researcher", "release_manager", "admin"] as const },
  { href: "/history", label: "History", roles: null },
  { href: "/confluence", label: "Confluence", roles: null },
  { href: "/validation", label: "Validation", roles: null },
  { href: "/virustotal", label: "VT Retrohunt", roles: ["researcher", "release_manager", "admin"] as const },
  { href: "/compare", label: "Compare", roles: null },
  { href: "/admin", label: "Admin", roles: ["admin"] as const },
];

export function Navbar() {
  const pathname = usePathname();
  const { user, logout, hasRole } = useAuth();

  if (!user) return null; // Don't show navbar on login page

  const visibleItems = navItems.filter(
    (item) => item.roles === null || item.roles.some((r) => hasRole(r))
  );

  return (
    <header className="border-b bg-white">
      <div className="container mx-auto flex h-14 items-center px-4">
        <Link href="/" className="mr-8 text-lg font-bold text-slate-900">
          Detection Hub
        </Link>
        <nav className="flex gap-1">
          {visibleItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "rounded-md px-3 py-2 text-sm font-medium transition-colors",
                pathname === item.href
                  ? "bg-slate-100 text-slate-900"
                  : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
              )}
            >
              {item.label}
            </Link>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-3">
          <span className="text-sm text-slate-600">{user.username}</span>
          <Badge variant="outline" className="text-xs">{user.role}</Badge>
          <Button variant="outline" size="sm" onClick={logout}>
            Sign Out
          </Button>
        </div>
      </div>
    </header>
  );
}
