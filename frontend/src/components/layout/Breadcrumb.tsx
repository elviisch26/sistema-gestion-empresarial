import { Link, useLocation } from "react-router-dom";

/**
 * Auto-generated breadcrumb from the current route path.
 * Maps path segments to human-readable labels.
 */
const LABEL_MAP: Record<string, string> = {
  "": "Inicio",
  clientes: "Clientes",
  productos: "Productos",
  inventario: "Inventario",
  ventas: "Ventas",
  dashboard: "Dashboard",
  reportes: "Reportes",
  usuarios: "Usuarios",
  roles: "Roles",
};

export default function Breadcrumb() {
  const { pathname } = useLocation();
  const segments = pathname.split("/").filter(Boolean);

  // Don't show breadcrumb on the login page.
  if (pathname === "/login") return null;

  const crumbs = segments.map((segment, index) => {
    const href = "/" + segments.slice(0, index + 1).join("/");
    const label = LABEL_MAP[segment] ?? segment;
    const isLast = index === segments.length - 1;
    return { href, label, isLast };
  });

  // Always prepend "Inicio" as the root.
  const allCrumbs = [{ href: "/", label: "Inicio", isLast: false }, ...crumbs];

  return (
    <nav aria-label="Breadcrumb" className="mb-4">
      <ol className="flex min-w-0 items-center gap-1.5 text-sm text-gray-500">
        {allCrumbs.map((crumb, idx) => (
          <li key={crumb.href} className="flex min-w-0 items-center gap-1.5">
            {idx > 0 && (
              <svg
                className="h-4 w-4 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 5l7 7-7 7"
                />
              </svg>
            )}
            {crumb.isLast ? (
              <span
                className="truncate whitespace-nowrap font-medium text-gray-900"
                aria-current="page"
              >
                {crumb.label}
              </span>
            ) : (
              <Link
                to={crumb.href}
                className="truncate whitespace-nowrap hover:text-primary-500 transition-colors"
              >
                {crumb.label}
              </Link>
            )}
          </li>
        ))}
      </ol>
    </nav>
  );
}
