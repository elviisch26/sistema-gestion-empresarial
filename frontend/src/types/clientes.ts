/** Mirrors the backend ClienteCreate schema.
 *  `sucursal_id` is omitted on purpose: the backend resolves the seeded
 *  default branch server-side when it is not provided.
 */
export interface ClienteCreate {
  nombre: string;
  email?: string | null;
  telefono?: string | null;
  tipo_doc: "DNI" | "CUIL" | "CUIT";
  num_doc: string;
}

/** Mirrors the backend ClienteUpdate schema (all fields optional). */
export interface ClienteUpdate {
  nombre?: string;
  email?: string | null;
  telefono?: string | null;
  tipo_doc?: "DNI" | "CUIL" | "CUIT";
  num_doc?: string;
}

/** Mirrors the backend ClienteResponse schema. */
export interface ClienteResponse {
  id: string;
  nombre: string;
  email: string | null;
  telefono: string | null;
  tipo_doc: string;
  num_doc: string;
  sucursal_id: string;
  activo: boolean;
  created_at: string;
  updated_at: string;
}

/** Paginated response from the backend. */
export interface PaginatedClientes {
  items: ClienteResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
