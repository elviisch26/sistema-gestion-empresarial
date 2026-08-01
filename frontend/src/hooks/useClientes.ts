import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  fetchClientes,
  fetchCliente,
  createCliente,
  updateCliente,
  deactivateCliente,
} from "../api/clientes";
import type {
  ClienteCreate,
  ClienteResponse,
  ClienteUpdate,
} from "../types/clientes";

const QUERY_KEY = "clientes" as const;

export function useClientesList(params: {
  search?: string;
  page?: number;
  page_size?: number;
}) {
  return useQuery({
    queryKey: [QUERY_KEY, params],
    queryFn: () => fetchClientes(params),
    placeholderData: (prev) => prev,
  });
}

export function useCliente(id: string | undefined) {
  return useQuery({
    queryKey: [QUERY_KEY, id],
    queryFn: () => fetchCliente(id!),
    enabled: !!id,
  });
}

export function useCreateCliente() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: ClienteCreate) => createCliente(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [QUERY_KEY] });
    },
  });
}

export function useUpdateCliente() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ClienteUpdate }) =>
      updateCliente(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [QUERY_KEY] });
    },
  });
}

export function useDeactivateCliente() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deactivateCliente(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [QUERY_KEY] });
    },
  });
}
