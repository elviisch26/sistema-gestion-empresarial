import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  fetchStock,
  fetchLowStock,
  ajustarStock,
  fetchMovimientos,
} from "../api/inventario";
import type { AjusteRequest } from "../types/inventario";

const STOCK_KEY = "stock" as const;
const MOVIMIENTOS_KEY = "movimientos" as const;

export function useStockList(params: {
  search?: string;
  page?: number;
  page_size?: number;
}) {
  return useQuery({
    queryKey: [STOCK_KEY, params],
    queryFn: () => fetchStock(params),
    placeholderData: (prev) => prev,
  });
}

export function useLowStock() {
  return useQuery({
    queryKey: [STOCK_KEY, "low"],
    queryFn: fetchLowStock,
  });
}

export function useAjustarStock() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: AjusteRequest) => ajustarStock(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [STOCK_KEY] });
      qc.invalidateQueries({ queryKey: [MOVIMIENTOS_KEY] });
    },
  });
}

export function useMovimientosList(params: {
  producto_id?: string;
  page?: number;
  page_size?: number;
}) {
  return useQuery({
    queryKey: [MOVIMIENTOS_KEY, params],
    queryFn: () => fetchMovimientos(params),
    placeholderData: (prev) => prev,
  });
}
