import api from "../lib/axios";
import type {
  AjusteRequest,
  Movimiento,
  PaginatedMovimientos,
  PaginatedStock,
  StockResponse,
} from "../types/inventario";

/**
 * Fetch paginated stock list with optional search.
 * GET /api/v1/inventario?search=&page=&page_size=
 */
export async function fetchStock(params: {
  search?: string;
  page?: number;
  page_size?: number;
}): Promise<PaginatedStock> {
  const { data } = await api.get<PaginatedStock>("/inventario", { params });
  return data;
}

/**
 * Fetch low-stock items.
 * GET /api/v1/inventario/bajo-stock
 */
export async function fetchLowStock(): Promise<StockResponse[]> {
  const { data } = await api.get<StockResponse[]>("/inventario/bajo-stock");
  return data;
}

/**
 * Record a stock adjustment (entrada/salida).
 * POST /api/v1/inventario/ajustar
 */
export async function ajustarStock(
  payload: AjusteRequest
): Promise<StockResponse> {
  const { data } = await api.post<StockResponse>(
    "/inventario/ajustar",
    payload
  );
  return data;
}

/**
 * Fetch paginated movement history with optional producto filter.
 * GET /api/v1/inventario/movimientos?producto_id=&page=&page_size=
 */
export async function fetchMovimientos(params: {
  producto_id?: string;
  page?: number;
  page_size?: number;
}): Promise<PaginatedMovimientos> {
  const { data } = await api.get<PaginatedMovimientos>(
    "/inventario/movimientos",
    { params }
  );
  return data;
}
