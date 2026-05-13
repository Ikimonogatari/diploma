"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  Users,
  Stethoscope,
  Settings,
  LogOut,
  ShieldCheck,
  Eye,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { createClient } from "@/lib/supabase/client";
import type { Role } from "@/lib/types";

const navItems = [
  {
    href: "/dashboard",
    label: "Хяналтын самбар",
    icon: LayoutDashboard,
    roles: ["admin", "doctor"] as Role[],
  },
  {
    href: "/patients",
    label: "Өвчтөнүүд",
    icon: Users,
    roles: ["admin", "doctor"] as Role[],
  },
  {
    href: "/diagnose",
    label: "Оношилгоо",
    icon: Stethoscope,
    roles: ["doctor"] as Role[],
  },
  {
    href: "/admin",
    label: "Удирдлага",
    icon: ShieldCheck,
    roles: ["admin"] as Role[],
  },
  {
    href: "/profile",
    label: "Тохиргоо",
    icon: Settings,
    roles: ["admin", "doctor", "patient"] as Role[],
  },
];

interface SidebarProps {
  role: Role;
}

export function Sidebar({ role }: SidebarProps) {
  const pathname = usePathname();
  const router = useRouter();

  async function handleSignOut() {
    const supabase = createClient();
    await supabase.auth.signOut();
    router.push("/login");
  }

  const filtered = navItems.filter((item) => item.roles.includes(role));

  return (
    <aside className="flex flex-col w-60 min-h-screen bg-[#0d1f38] border-r border-[#1a3356] px-3 py-6">
      {/* Brand */}
      <div className="mb-8 px-3 flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-sky-500/20 flex items-center justify-center shrink-0">
          <Eye className="w-4.5 h-4.5 text-sky-400" />
        </div>
        <div>
          <p className="text-xs font-semibold text-white leading-tight">RetinaScan</p>
          <p className="text-[10px] text-slate-400 leading-tight">Оношилгооны систем</p>
        </div>
      </div>

      {/* Divider */}
      <div className="h-px bg-[#1a3356] mb-4 mx-3" />

      <nav className="flex-1 space-y-0.5">
        {filtered.map((item) => {
          const Icon = item.icon;
          const active =
            pathname === item.href ||
            (item.href !== "/dashboard" && pathname.startsWith(item.href + "/"));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all",
                active
                  ? "bg-sky-500/15 text-sky-300 font-medium border border-sky-500/20"
                  : "text-slate-400 hover:bg-white/5 hover:text-slate-200"
              )}
            >
              <Icon className={cn("w-4 h-4 shrink-0", active ? "text-sky-400" : "text-slate-500")} />
              {item.label}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="h-px bg-[#1a3356] mb-3 mx-3" />
      <button
        onClick={handleSignOut}
        className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-all"
      >
        <LogOut className="w-4 h-4 shrink-0" />
        Гарах
      </button>
    </aside>
  );
}
