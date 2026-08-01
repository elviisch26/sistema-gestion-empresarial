import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  fetchProductos,
  fetchProducto,
  createProducto,
  updateProducto,
  deactivateProducto,
  fetchCategorias,
  createCategoria,
  updateCategoria,
  deleteCategoria,
} from "../api/productos";
import type {
  CategoriaCreate,
  ProductoCreate,
  ProductoUpdate,
} from "../types/productos";

const PRODUCTOS_KEY = "productos" as const;
const CATEGORIAS_KEY = "categorias" as const;

/* ── Productos ─────────────────────────────────────────────────────── */

export function useProductosList(params: {
  categoria_id?: string;
  page?: number;
  page_size?: number;
}) {
  return useQuery({
    queryKey: [PRODUCTOS_KEY, params],
    queryFn: () => fetchProductos(params),
    placeholderData: (prev) => prev,
  });
}

export function useProducto(id: string | undefined) {
  return useQuery({
    queryKey: [PRODUCTOS_KEY, id],
    queryFn: () => fetchProducto(id!),
    enabled: !!id,
  });
}

export function useCreateProducto() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: ProductoCreate) => createProducto(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [PRODUCTOS_KEY] });
    },
  });
}

export function useUpdateProducto() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: ProductoUpdate }) =>
      updateProducto(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [PRODUCTOS_KEY] });
    },
  });
}

export function useDeactivateProducto() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deactivateProducto(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [PRODUCTOS_KEY] });
    },
  });
}

/* ── Categorias ────────────────────────────────────────────────────── */

export function useCategoriasList() {
  return useQuery({
    queryKey: [CATEGORIAS_KEY],
    queryFn: () => fetchCategorias(),
  });
}

export function useCreateCategoria() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: CategoriaCreate) => createCategoria(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [CATEGORIAS_KEY] });
    },
  });
}

export function useUpdateCategoria() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: CategoriaCreate }) =>
      updateCategoria(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [CATEGORIAS_KEY] });
    },
  });
}

export function useDeleteCategoria() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteCategoria(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: [CATEGORIAS_KEY] });
    },
  });
}
