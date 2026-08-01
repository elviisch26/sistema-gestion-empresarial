import { useState, useCallback } from "react";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import Table, { type Column } from "../../components/ui/Table";
import Badge from "../../components/ui/Badge";
import Modal from "../../components/ui/Modal";
import { usePagination } from "../../hooks/usePagination";
import {
  useProductosList,
  useCreateProducto,
  useUpdateProducto,
  useDeactivateProducto,
  useCategoriasList,
} from "../../hooks/useProductos";
import type { ProductoResponse } from "../../types/productos";
import { currency, percentage, date } from "../../lib/format";
import ProductoForm, { type ProductoFormData } from "./ProductoForm";
import CategoriaManager from "./CategoriaManager";

/* ── Columns ───────────────────────────────────────────────────────── */

const columns: Column<ProductoResponse>[] = [
  { key: "codigo_sku", header: "SKU" },
  { key: "nombre", header: "Nombre", sortable: true },
  {
    key: "precio",
    header: "Precio",
    render: (p) => currency(p.precio),
  },
  {
    key: "iva_porcentaje",
    header: "IVA",
    render: (p) => percentage(p.iva_porcentaje),
  },
  {
    key: "categoria_nombre",
    header: "Categoría",
  },
  {
    key: "created_at",
    header: "Creado",
    render: (p) => date(p.created_at),
  },
  {
    key: "activo",
    header: "Estado",
    render: (p) =>
      p.activo ? (
        <Badge variant="success">Activo</Badge>
      ) : (
        <Badge variant="danger">Inactivo</Badge>
      ),
  },
];

/* ── Page ──────────────────────────────────────────────────────────── */

export default function ProductosPage() {
  const [categoryFilter, setCategoryFilter] = useState("");
  const { page, pageSize, setPage, resetPage } = usePagination(20);
  const [sortKey, setSortKey] = useState<string>("nombre");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");

  /* Modal state */
  const [modalOpen, setModalOpen] = useState(false);
  const [editingProducto, setEditingProducto] =
    useState<ProductoResponse | null>(null);

  /* Queries */
  const { data, isLoading } = useProductosList({
    categoria_id: categoryFilter || undefined,
    page,
    page_size: pageSize,
  });

  const { data: catData } = useCategoriasList();
  const categorias = catData ?? [];

  const createMutation = useCreateProducto();
  const updateMutation = useUpdateProducto();
  const deactivateMutation = useDeactivateProducto();

  const handleCategoryFilter = useCallback(
    (e: React.ChangeEvent<HTMLSelectElement>) => {
      setCategoryFilter(e.target.value);
      resetPage();
    },
    [resetPage]
  );

  const handleSort = useCallback(
    (key: string) => {
      if (sortKey === key) {
        setSortDir((d) => (d === "asc" ? "desc" : "asc"));
      } else {
        setSortKey(key);
        setSortDir("asc");
      }
    },
    [sortKey]
  );

  const openCreate = useCallback(() => {
    setEditingProducto(null);
    setModalOpen(true);
  }, []);

  const openEdit = useCallback((producto: ProductoResponse) => {
    setEditingProducto(producto);
    setModalOpen(true);
  }, []);

  const closeModal = useCallback(() => {
    setModalOpen(false);
    setEditingProducto(null);
  }, []);

  const handleSubmit = useCallback(
    async (formData: ProductoFormData) => {
      if (editingProducto) {
        await updateMutation.mutateAsync({
          id: editingProducto.id,
          data: formData,
        });
      } else {
        await createMutation.mutateAsync(formData);
      }
      closeModal();
    },
    [editingProducto, createMutation, updateMutation, closeModal]
  );

  const handleDeactivate = useCallback(
    async (id: string) => {
      if (window.confirm("¿Desactivar este producto?")) {
        await deactivateMutation.mutateAsync(id);
      }
    },
    [deactivateMutation]
  );

  const categoryOptions = [
    { value: "", label: "Todas las categorías" },
    ...categorias
      .filter((c) => c.activo)
      .map((c) => ({ value: c.id, label: c.nombre })),
  ];

  const sortedData = data?.items
    ? [...data.items].sort((a, b) => {
        const aVal = String(a[sortKey as keyof ProductoResponse] ?? "");
        const bVal = String(b[sortKey as keyof ProductoResponse] ?? "");
        const cmp = aVal.localeCompare(bVal, "es");
        return sortDir === "asc" ? cmp : -cmp;
      })
    : [];

  return (
    <div>
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Productos</h1>
          <p className="mt-1 text-sm text-gray-500">
            Gestión de productos y categorías.
          </p>
        </div>
        <div className="flex gap-2">
          <CategoriaManager />
          <Button onClick={openCreate}>+ Nuevo producto</Button>
        </div>
      </div>

      {/* Filters */}
      <div className="mb-4">
        <Select
          options={categoryOptions}
          value={categoryFilter}
          onChange={handleCategoryFilter}
        />
      </div>

      {/* Table */}
      <Table
        columns={columns}
        data={sortedData}
        sortKey={sortKey}
        sortDir={sortDir}
        onSort={handleSort}
        onRowClick={openEdit}
        isLoading={isLoading}
        emptyMessage="No se encontraron productos."
        keyExtractor={(p) => p.id}
      />

      {/* Pagination */}
      {data && data.total_pages > 1 && (
        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-sm text-gray-600">
          <span>
            Página {data.page} de {data.total_pages} ({data.total} registros)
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

      {/* Create / Edit Modal */}
      <Modal
        open={modalOpen}
        onClose={closeModal}
        title={editingProducto ? "Editar producto" : "Nuevo producto"}
        size="lg"
      >
        <ProductoForm
          producto={editingProducto}
          categorias={categorias}
          onSubmit={handleSubmit}
          onCancel={closeModal}
          isSubmitting={
            createMutation.isPending || updateMutation.isPending
          }
        />
      </Modal>
    </div>
  );
}
