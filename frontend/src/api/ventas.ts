import api from "../lib/axios";
import type {
  PaginatedVentas,
  VentaCreate,
  VentaResponse,
} from "../types/ventas";

/**
 * Fetch paginated list of ventas with optional filters.
 * GET /api/v1/ventas?page=&page_size=&estado=&cliente_id=&fecha_desde=&fecha_hasta=
 */
export async function fetchVentas(params: {
  page?: number;
  page_size?: number;
  estado?: string;
  cliente_id?: string;
  fecha_desde?: string;
  fecha_hasta?: string;
}): Promise<PaginatedVentas> {
  const { data } = await api.get<PaginatedVentas>("/ventas", { params });
  return data;
}

/**
 * Fetch a single venta by ID (includes items + pagos).
 * GET /api/v1/ventas/{id}
 */
export async function fetchVenta(id: string): Promise<VentaResponse> {
  const { data } = await api.get<VentaResponse>(`/ventas/${id}`);
  return data;
}

/**
 * Create a new venta with items and pagos.
 * POST /api/v1/ventas
 */
export async function createVenta(
  payload: VentaCreate
): Promise<VentaResponse> {
  const { data } = await api.post<VentaResponse>("/ventas", payload);
  return data;
}

/**
 * Void (anular) a venta — restores stock, sets estado to anulada.
 * POST /api/v1/ventas/{id}/anular
 */
export async function anularVenta(id: string): Promise<VentaResponse> {
  const { data } = await api.post<VentaResponse>(`/ventas/${id}/anular`);
  return data;
}

/**
 * Download the PDF recibo for a venta (returns blob).
 * GET /api/v1/ventas/{id}/recibo
 */
export async function descargarRecibo(id: string): Promise<Blob> {
  const { data } = await api.get<Blob>(`/ventas/${id}/recibo`, {
    responseType: "blob",
  });
  return data;
}
