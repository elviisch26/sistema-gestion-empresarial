/** Mirrors the backend DetalleVentaCreate schema (line item in a sale). */
export interface DetalleVentaCreate {
  producto_id: string;
  cantidad: number;
  precio_unitario: number;
  iva_porcentaje: number;
}

/** Mirrors the backend PagoCreate schema (payment in a sale). */
export interface PagoCreate {
  monto: number;
  metodo_pago: string;
}

/** Mirrors the backend VentaCreate schema.
 *  `sucursal_id` is omitted on purpose: the backend resolves the seeded
 *  default branch server-side when it is not provided.
 */
export interface VentaCreate {
  cliente_id: string;
  items: DetalleVentaCreate[];
  pagos: PagoCreate[];
}

/** Mirrors the backend DetalleVenta schema (line item in response). */
export interface DetalleVenta {
  id: string;
  producto_id: string;
  producto_nombre: string;
  cantidad: number;
  precio_unitario: number;
  subtotal: number;
  iva_porcentaje: number;
}

/** Mirrors the backend Pago schema (payment in response). */
export interface Pago {
  id: string;
  monto: number;
  metodo_pago: string;
}

/** Mirrors the backend VentaResponse schema. */
export interface VentaResponse {
  id: string;
  cliente_id: string;
  cliente_nombre: string;
  items: DetalleVenta[];
  pagos: Pago[];
  total: number;
  iva_total: number;
  estado: "activa" | "anulada";
  created_at: string;
  updated_at: string;
}

/** Paginated response for ventas. */
export interface PaginatedVentas {
  items: VentaResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
