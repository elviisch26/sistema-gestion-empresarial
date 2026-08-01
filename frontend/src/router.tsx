import { lazy, Suspense, type ReactNode } from "react";
import { createBrowserRouter, Navigate } from "react-router-dom";
import AuthGuard from "./components/auth/AuthGuard";
import ShellLayout from "./components/layout/ShellLayout";
import ErrorBoundary from "./components/error/ErrorBoundary";

/* ── Lazy-loaded pages ─────────────────────────────────────────────── */

const LoginPage = lazy(() => import("./pages/LoginPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const ClientesPage = lazy(() => import("./pages/clientes/ClientesPage"));
const ProductosPage = lazy(() => import("./pages/productos/ProductosPage"));
const InventarioPage = lazy(() => import("./pages/inventario/InventarioPage"));
const VentasPage = lazy(() => import("./pages/ventas/VentasPage"));
const VentaCreatePage = lazy(() => import("./pages/ventas/VentaCreatePage"));
const VentaDetailPage = lazy(() => import("./pages/ventas/VentaDetailPage"));
const ReportesPage = lazy(() => import("./pages/ReportesPage"));
const UsuariosPage = lazy(() => import("./pages/UsuariosPage"));
const RolesPage = lazy(() => import("./pages/RolesPage"));

/* ── Lazy Suspense wrapper ─────────────────────────────────────────── */

function Lazy({ children }: { children: ReactNode }) {
  return (
    <ErrorBoundary>
      <Suspense
        fallback={
          <div className="flex h-64 items-center justify-center">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary-500 border-t-transparent" />
          </div>
        }
      >
        {children}
      </Suspense>
    </ErrorBoundary>
  );
}

/* ── Router definition ─────────────────────────────────────────────── */

export const router = createBrowserRouter(
  [
    {
      path: "/login",
      element: (
        <Lazy>
          <LoginPage />
        </Lazy>
      ),
    },
    {
      path: "/",
      element: <AuthGuard />,
      children: [
        {
          element: <ShellLayout />,
          children: [
            { index: true, element: <Lazy><DashboardPage /></Lazy> },
            { path: "clientes", element: <Lazy><ClientesPage /></Lazy> },
            { path: "productos", element: <Lazy><ProductosPage /></Lazy> },
            { path: "inventario", element: <Lazy><InventarioPage /></Lazy> },
            { path: "ventas", element: <Lazy><VentasPage /></Lazy> },
            { path: "ventas/nueva", element: <Lazy><VentaCreatePage /></Lazy> },
            { path: "ventas/:id", element: <Lazy><VentaDetailPage /></Lazy> },
            { path: "reportes", element: <Lazy><ReportesPage /></Lazy> },
            { path: "usuarios", element: <Lazy><UsuariosPage /></Lazy> },
            { path: "roles", element: <Lazy><RolesPage /></Lazy> },
          ],
        },
      ],
    },
    {
      path: "*",
      element: <Navigate to="/" replace />,
    },
  ],
  { future: { v7_startTransition: true } }
);
