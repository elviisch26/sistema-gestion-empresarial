import { NavLink } from "react-router-dom";
import { cn } from "../../lib/utils";

/* ── Navigation items ──────────────────────────────────────────────── */

interface NavItem {
  to: string;
  label: string;
  icon: string; // SVG path or emoji — will be replaced with an icon component later
  permission?: string;
}

const navItems: NavItem[] = [
  { to: "/", label: "Dashboard", icon: "📊" },
  { to: "/clientes", label: "Clientes", icon: "👥" },
  { to: "/productos", label: "Productos", icon: "📦" },
  { to: "/inventario", label: "Inventario", icon: "📋" },
  { to: "/ventas", label: "Ventas", icon: "💰" },
  { to: "/reportes", label: "Reportes", icon: "📈" },
  { to: "/usuarios", label: "Usuarios", icon: "👤", permission: "usuarios.list" },
  { to: "/roles", label: "Roles", icon: "🔐", permission: "roles.list" },
];

/* ── Props ─────────────────────────────────────────────────────────── */

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
}

/* ── Component ─────────────────────────────────────────────────────── */

export default function Sidebar({ collapsed, onToggle }: SidebarProps) {
  return (
    <aside
      className={cn(
        "fixed left-0 top-0 z-40 flex h-screen flex-col bg-sidebar text-white transition-all duration-300",
        collapsed ? "w-16" : "w-64"
      )}
    >
      {/* Brand / Logo */}
      <div className="flex h-16 items-center justify-between px-4">
        {!collapsed && (
          <span className="truncate text-lg font-bold tracking-tight">
            SGE
          </span>
        )}
        <button
          onClick={onToggle}
          className="rounded-lg p-1.5 min-h-9 min-w-9 hover:bg-sidebar-hover focus:outline-none"
          aria-label={collapsed ? "Expandir sidebar" : "Colapsar sidebar"}
        >
          {collapsed ? "→" : "←"}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? "bg-sidebar-active text-white"
                  : "text-gray-300 hover:bg-sidebar-hover hover:text-white"
              )
            }
          >
            <span className="text-lg" aria-hidden>
              {item.icon}
            </span>
            {!collapsed && <span className="truncate">{item.label}</span>}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
