import api from "../lib/axios";
import type {
  Categoria,
  CategoriaCreate,
  PaginatedProductos,
  ProductoCreate,
  ProductoResponse,
  ProductoUpdate,
} from "../types/productos";

/* ── Productos ─────────────────────────────────────────────────────── */

/**
 * Fetch paginated list of productos with optional category filter.
 * GET /api/v1/productos?categoria_id=&page=&page_size=
 */
export async function fetchProductos(params: {
  categoria_id?: string;
  page?: number;
  page_size?: number;
}): Promise<PaginatedProductos> {
  const { data } = await api.get<PaginatedProductos>("/productos", { params });
  return data;
}

/**
 * Fetch a single producto by ID.
 * GET /api/v1/productos/{id}
 */
export async function fetchProducto(id: string): Promise<ProductoResponse> {
  const { data } = await api.get<ProductoResponse>(`/productos/${id}`);
  return data;
}

/**
 * Create a new producto.
 * POST /api/v1/productos
 */
export async function createProducto(
  payload: ProductoCreate
): Promise<ProductoResponse> {
  const { data } = await api.post<ProductoResponse>("/productos", payload);
  return data;
}

/**
 * Update an existing producto.
 * PUT /api/v1/productos/{id}
 */
export async function updateProducto(
  id: string,
  payload: ProductoUpdate
): Promise<ProductoResponse> {
  const { data } = await api.put<ProductoResponse>(
    `/productos/${id}`,
    payload
  );
  return data;
}

/**
 * Soft-delete a producto.
 * DELETE /api/v1/productos/{id}
 */
export async function deactivateProducto(id: string): Promise<void> {
  await api.delete(`/productos/${id}`);
}

/* ── Categorias ────────────────────────────────────────────────────── */

/**
 * Fetch all categorias. The backend returns a bare list
 * (GET /api/v1/productos/categorias → list[CategoriaResponse]).
 */
export async function fetchCategorias(): Promise<Categoria[]> {
  const { data } = await api.get<Categoria[]>("/productos/categorias");
  return data;
}

/**
 * Create a new categoria.
 * POST /api/v1/productos/categorias
 */
export async function createCategoria(
  payload: CategoriaCreate
): Promise<Categoria> {
  const { data } = await api.post<Categoria>(
    "/productos/categorias",
    payload
  );
  return data;
}

/**
 * Update a categoria.
 * PUT /api/v1/productos/categorias/{id}
 */
export async function updateCategoria(
  id: string,
  payload: CategoriaCreate
): Promise<Categoria> {
  const { data } = await api.put<Categoria>(
    `/productos/categorias/${id}`,
    payload
  );
  return data;
}

/**
 * Delete a categoria.
 * DELETE /api/v1/productos/categorias/{id}
 */
export async function deleteCategoria(id: string): Promise<void> {
  await api.delete(`/productos/categorias/${id}`);
}
