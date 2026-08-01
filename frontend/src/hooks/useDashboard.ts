import { useQuery } from "@tanstack/react-query";
import { fetchKPI, fetchTendencias, fetchTopProductos } from "../api/dashboard";
import type { Agrupacion } from "../types/dashboard";

const QUERY_KEY = "dashboard" as const;

export function useKPI() {
  return useQuery({
    queryKey: [QUERY_KEY, "kpi"],
    queryFn: fetchKPI,
    staleTime: 1000 * 60 * 5, // 5 min — KPI data is cached server-side
  });
}

export function useTendencias(agrupacion: Agrupacion = "daily", dias: number = 30) {
  return useQuery({
    queryKey: [QUERY_KEY, "tendencias", agrupacion, dias],
    queryFn: () => fetchTendencias({ agrupacion, dias }),
    staleTime: 1000 * 60 * 5,
  });
}

export function useTopProductos(limite: number = 5) {
  return useQuery({
    queryKey: [QUERY_KEY, "top-productos", limite],
    queryFn: () => fetchTopProductos({ limite }),
    staleTime: 1000 * 60 * 5,
  });
}
