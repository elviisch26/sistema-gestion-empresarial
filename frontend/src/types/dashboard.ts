/** Mirrors the backend DashboardKPI response. */
export interface DashboardKPI {
  ventas_hoy: number;
  ventas_hoy_count: number;
  ventas_mes: number;
  ventas_mes_count: number;
  ventas_anio: number;
  total_clientes: number;
  total_productos: number;
  stock_bajo: number;
}

/** Single data point in a trend series. */
export interface TrendPoint {
  periodo: string;
  total: number;
  count: number;
}

/** Aggregation group for trend chart. */
export type Agrupacion = "daily" | "weekly" | "monthly";

/** Top-selling product from the backend. */
export interface TopProduct {
  producto_id: string;
  producto_nombre: string;
  sku: string;
  total_vendido: number;
  ingresos_totales: number;
}
