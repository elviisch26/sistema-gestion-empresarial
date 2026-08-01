import api from "../lib/axios";
import type {
  ClienteCreate,
  ClienteResponse,
  ClienteUpdate,
  PaginatedClientes,
} from "../types/clientes";

/**
 * Fetch paginated list of clientes with optional search.
 * GET /api/v1/clientes?search=&page=&page_size=
 */
export async function fetchClientes(params: {
  search?: string;
  page?: number;
  page_size?: number;
}): Promise<PaginatedClientes> {
  const { data } = await api.get<PaginatedClientes>("/clientes", { params });
  return data;
}

/**
 * Fetch a single cliente by ID.
 * GET /api/v1/clientes/{id}
 */
export async function fetchCliente(id: string): Promise<ClienteResponse> {
  const { data } = await api.get<ClienteResponse>(`/clientes/${id}`);
  return data;
}

/**
 * Create a new cliente.
 * POST /api/v1/clientes
 */
export async function createCliente(
  payload: ClienteCreate
): Promise<ClienteResponse> {
  const { data } = await api.post<ClienteResponse>("/clientes", payload);
  return data;
}

/**
 * Update an existing cliente.
 * PUT /api/v1/clientes/{id}
 */
export async function updateCliente(
  id: string,
  payload: ClienteUpdate
): Promise<ClienteResponse> {
  const { data } = await api.put<ClienteResponse>(
    `/clientes/${id}`,
    payload
  );
  return data;
}

/**
 * Soft-delete a cliente.
 * DELETE /api/v1/clientes/{id}
 */
export async function deactivateCliente(id: string): Promise<void> {
  await api.delete(`/clientes/${id}`);
}
