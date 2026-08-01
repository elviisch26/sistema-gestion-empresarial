/** Mirrors the backend StockResponse schema. */
export interface StockResponse {
  id: string;
  producto_id: string;
  producto_nombre: string;
  producto_sku: string;
  cantidad: number;
  cantidad_minima: number;
  updated_at: string;
}

/** Mirrors the backend AjusteRequest schema.
 *  There is no `tipo` field: the sign of `cantidad` drives the direction
 *  (positive = entrada/adjustment in, negative = salida/adjustment out).
 *  `sucursal_id` is omitted on purpose: the backend resolves the seeded
 *  default branch server-side when it is not provided.
 */
export interface AjusteRequest {
  producto_id: string;
  cantidad: number;
  motivo?: string | null;
}

/** Mirrors the backend Movimiento schema. */
export interface Movimiento {
  id: string;
  producto_id: string;
  producto_nombre: string;
  tipo: "entrada" | "salida";
  cantidad: number;
  cantidad_resultante: number;
  motivo: string;
  created_at: string;
}

/** Paginated response for inventario. */
export interface PaginatedStock {
  items: StockResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

/** Paginated response for movimientos. */
export interface PaginatedMovimientos {
  items: Movimiento[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
