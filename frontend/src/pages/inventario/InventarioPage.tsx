import { useState, useCallback } from "react";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Table, { type Column } from "../../components/ui/Table";
import Badge from "../../components/ui/Badge";
import Modal from "../../components/ui/Modal";
import { usePagination } from "../../hooks/usePagination";
import {
  useStockList,
  useAjustarStock,
} from "../../hooks/useInventario";
import { useProductosList } from "../../hooks/useProductos";
import type { StockResponse } from "../../types/inventario";
import AjusteForm, { type AjusteFormData } from "./AjusteForm";
import MovimientosPage from "./MovimientosPage";

/* ── Columns ───────────────────────────────────────────────────────── */

const columns: Column<StockResponse>[] = [
  { key: "producto_sku", header: "SKU" },
  { key: "producto_nombre", header: "Producto" },
  {
    key: "cantidad",
    header: "Stock actual",
    render: (s) => {
      const isLow = s.cantidad <= s.cantidad_minima;
      return (
        <span className={isLow ? "text-danger font-semibold" : ""}>
          {s.cantidad}
          {isLow && (
            <Badge variant="danger" className="ml-2">
              Stock bajo
            </Badge>
          )}
        </span>
      );
    },
  },
  {
    key: "cantidad_minima",
    header: "Stock mínimo",
    render: (s) => s.cantidad_minima,
  },
];

/* ── Page ──────────────────────────────────────────────────────────── */

export default function InventarioPage() {
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const { page, pageSize, setPage, resetPage } = usePagination(20);

  /* Ajuste modal */
  const [ajusteOpen, setAjusteOpen] = useState(false);

  /* Movimientos tab */
  const [showMovimientos, setShowMovimientos] = useState(false);

  const { data, isLoading } = useStockList({
    search: debouncedSearch || undefined,
    page,
    page_size: pageSize,
  });

  const { data: prodData } = useProductosList({ page_size: 100 });
  const productos = prodData?.items ?? [];

  const ajustarMutation = useAjustarStock();

  /* Search with debounce */
  const handleSearchChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      setSearch(e.target.value);
      const timeout = setTimeout(() => {
        setDebouncedSearch(e.target.value);
        resetPage();
      }, 300);
      return () => clearTimeout(timeout);
    },
    [resetPage]
  );

  const handleAjusteSubmit = useCallback(
    async (formData: AjusteFormData) => {
      // Backend contract: no `tipo` field — the sign of `cantidad` drives the
      // direction (positive = entrada, negative = salida). `sucursal_id` is
      // omitted on purpose — the backend resolves the seeded default branch.
      await ajustarMutation.mutateAsync({
        producto_id: formData.producto_id,
        cantidad:
          formData.tipo === "salida" ? -formData.cantidad : formData.cantidad,
        motivo: formData.motivo,
      });
      setAjusteOpen(false);
    },
    [ajustarMutation]
  );

  const productoOptions = productos
    .filter((p) => p.activo)
    .map((p) => ({ value: p.id, label: `${p.codigo_sku} — ${p.nombre}` }));

  const stockData = data?.items ?? [];

  return (
    <div>
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inventario</h1>
          <p className="mt-1 text-sm text-gray-500">
            Control de stock y ajustes.
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            variant={showMovimientos ? "primary" : "secondary"}
            onClick={() => setShowMovimientos((v) => !v)}
          >
            {showMovimientos ? "Ver stock" : "Movimientos"}
          </Button>
          {!showMovimientos && (
            <Button onClick={() => setAjusteOpen(true)}>
              + Ajustar stock
            </Button>
          )}
        </div>
      </div>

      {showMovimientos ? (
        <MovimientosPage />
      ) : (
        <>
          {/* Search */}
          <div className="mb-4">
            <Input
              placeholder="Buscar por producto o SKU..."
              value={search}
              onChange={handleSearchChange}
            />
          </div>

          {/* Table */}
          <Table
            columns={columns}
            data={stockData}
            isLoading={isLoading}
            emptyMessage="No hay registros de inventario."
            keyExtractor={(s) => s.id}
          />

          {/* Pagination */}
          {data && data.total_pages > 1 && (
            <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-sm text-gray-600">
              <span>
                Página {data.page} de {data.total_pages} ({data.total}{" "}
                registros)
              </span>
              <div className="flex gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                >
                  Anterior
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={page >= data.total_pages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Siguiente
                </Button>
              </div>
            </div>
          )}
        </>
      )}

      {/* Ajuste Modal */}
      <Modal
        open={ajusteOpen}
        onClose={() => setAjusteOpen(false)}
        title="Ajustar stock"
        size="md"
      >
        <AjusteForm
          productoOptions={productoOptions}
          onSubmit={handleAjusteSubmit}
          onCancel={() => setAjusteOpen(false)}
          isSubmitting={ajustarMutation.isPending}
        />
      </Modal>
    </div>
  );
}
