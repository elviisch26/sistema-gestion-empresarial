import api from "../lib/axios";
import type { DashboardKPI, TrendPoint, TopProduct, Agrupacion } from "../types/dashboard";

/**
 * Fetch dashboard KPI summary.
 * GET /api/v1/dashboard/kpi
 */
export async function fetchKPI(): Promise<DashboardKPI> {
  const { data } = await api.get<DashboardKPI>("/dashboard/kpi");
  return data;
}

/**
 * Fetch sales trend data with aggregation.
 * GET /api/v1/dashboard/tendencias?agrupacion=&dias=
 */
export async function fetchTendencias(params: {
  agrupacion?: Agrupacion;
  dias?: number;
}): Promise<TrendPoint[]> {
  const { data } = await api.get<TrendPoint[]>("/dashboard/tendencias", { params });
  return data;
}

/**
 * Fetch top-selling products.
 * GET /api/v1/dashboard/top-productos?limite=
 */
export async function fetchTopProductos(params?: {
  limite?: number;
}): Promise<TopProduct[]> {
  const { data } = await api.get<TopProduct[]>("/dashboard/top-productos", { params });
  return data;
}
