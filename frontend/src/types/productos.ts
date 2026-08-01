/** Mirrors the backend Categoria schema. */
export interface Categoria {
  id: string;
  nombre: string;
  descripcion?: string | null;
  activo: boolean;
}

/** Mirrors the backend CategoriaCreate schema. */
export interface CategoriaCreate {
  nombre: string;
  descripcion?: string | null;
}

/** Computed IVA breakdown for display. */
export interface IVABreakdown {
  iva_porcentaje: number;
  iva_monto: number;
  precio_sin_iva: number;
  precio_con_iva: number;
}

/** Mirrors the backend ProductoCreate schema. */
export interface ProductoCreate {
  codigo_sku: string;
  nombre: string;
  precio: number;
  iva_porcentaje: number;
  categoria_id: string;
}

/** Mirrors the backend ProductoUpdate schema. */
export interface ProductoUpdate {
  codigo_sku?: string;
  nombre?: string;
  precio?: number;
  iva_porcentaje?: number;
  categoria_id?: string;
}

/** Mirrors the backend ProductoResponse schema. */
export interface ProductoResponse {
  id: string;
  codigo_sku: string;
  nombre: string;
  precio: number;
  iva_porcentaje: number;
  categoria_id: string;
  categoria_nombre: string;
  activo: boolean;
  created_at: string;
  updated_at: string;
}

/** Paginated response for productos. */
export interface PaginatedProductos {
  items: ProductoResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
