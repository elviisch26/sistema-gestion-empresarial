import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  fetchVentas,
  fetchVenta,
  createVenta,
  anularVenta,
} from "../api/ventas";
import type { VentaCreate } from "../types/ventas";

const QUERY_KEY = "ventas" as const;

export function useVentasList(params: {
  page?: number;
  page_size?: number;
  estado?: string;
  cliente_id?: string;
  fecha_desde?: string;
  fecha_hasta?: string;
}) {
  return useQuery({
    queryKey: [QUERY_KEY, params],
    queryFn: () => fetchVentas(params),
    placeholderData: (prev) => prev,
  });
}

export function useVenta(id: string | undefined) {
  return useQuery({
    queryKey: [QUERY_KEY, id],
    queryFn: () => fetchVenta(id!),
    enabled: !!id,
  });
}

export function useCreateVenta() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: VentaCreate) => createVenta(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [QUERY_KEY] });
    },
  });
}

export function useAnularVenta() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => anularVenta(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [QUERY_KEY] });
    },
  });
}
