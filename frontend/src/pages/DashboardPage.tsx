import { useMemo } from "react";
import KPICard from "../components/dashboard/KPICard";
import TrendChart from "../components/dashboard/TrendChart";
import TopProductsTable from "../components/dashboard/TopProductsTable";
import { useKPI, useTendencias, useTopProductos } from "../hooks/useDashboard";
import { currency } from "../lib/format";

/* ── Icons (inline SVG) ────────────────────────────────────────────── */

const iconVentas = (
  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
  </svg>
);

const iconTicket = (
  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 14l6-6m-5.5.5h.01m4.99 5h.01M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16l3.5-2 3.5 2 3.5-2 3.5 2zM10 8.5a.5.5 0 11-1 0 .5.5 0 011 0zm5 5a.5.5 0 11-1 0 .5.5 0 011 0z" />
  </svg>
);

const iconProduct = (
  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
  </svg>
);

const iconClients = (
  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
  </svg>
);

/* ── Page ──────────────────────────────────────────────────────────── */

export default function DashboardPage() {
  const { data: kpi, isLoading: kpiLoading } = useKPI();
  const { data: tendencias, isLoading: tendenciasLoading } = useTendencias();
  const { data: topProductos, isLoading: topLoading } = useTopProductos();

  const ticketPromedioHoy = useMemo(() => {
    if (!kpi || kpi.ventas_hoy_count === 0) return "—";
    return currency(kpi.ventas_hoy / kpi.ventas_hoy_count);
  }, [kpi]);

  return (
    <div>
      {/* Page title */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Indicadores y tendencias del negocio.
        </p>
      </div>

      {/* KPI Grid */}
      <div className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KPICard
          icon={iconVentas}
          label="Ventas Hoy"
          value={kpi ? currency(kpi.ventas_hoy) : "—"}
          trend={
            kpi
              ? {
                  direction: kpi.ventas_hoy > 0 ? "up" : "down",
                  text: `${kpi.ventas_hoy_count} ventas`,
                }
              : undefined
          }
          isLoading={kpiLoading}
        />
        <KPICard
          icon={iconTicket}
          label="Ticket Promedio Hoy"
          value={ticketPromedioHoy}
          isLoading={kpiLoading}
        />
        <KPICard
          icon={iconProduct}
          label="Producto Top"
          value={topProductos?.[0]?.producto_nombre ?? "—"}
          trend={
            topProductos?.[0]
              ? {
                  direction: "up",
                  text: currency(topProductos[0].ingresos_totales),
                }
              : undefined
          }
          isLoading={topLoading}
        />
        <KPICard
          icon={iconClients}
          label="Clientes Activos"
          value={kpi?.total_clientes?.toLocaleString("es-AR") ?? "—"}
          isLoading={kpiLoading}
        />
      </div>

      {/* Trend chart + Top products */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <TrendChart
            data={tendencias ?? []}
            isLoading={tendenciasLoading}
          />
        </div>
        <div>
          <TopProductsTable
            data={topProductos ?? []}
            isLoading={topLoading}
          />
        </div>
      </div>
    </div>
  );
}
