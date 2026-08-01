import { useState, useCallback } from "react";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Table, { type Column } from "../../components/ui/Table";
import Badge from "../../components/ui/Badge";
import Modal from "../../components/ui/Modal";
import { usePagination } from "../../hooks/usePagination";
import {
  useClientesList,
  useCreateCliente,
  useUpdateCliente,
  useDeactivateCliente,
} from "../../hooks/useClientes";
import type { ClienteResponse } from "../../types/clientes";
import ClienteForm, { type ClienteFormData } from "./ClienteForm";
import { date } from "../../lib/format";

/* ── Columns ───────────────────────────────────────────────────────── */

const columns: Column<ClienteResponse>[] = [
  { key: "nombre", header: "Nombre", sortable: true },
  {
    key: "email",
    header: "Email",
    render: (c) => c.email ?? "—",
  },
  {
    key: "tipo_doc",
    header: "Doc.",
    render: (c) => `${c.tipo_doc} ${c.num_doc}`,
  },
  {
    key: "telefono",
    header: "Teléfono",
    render: (c) => c.telefono ?? "—",
  },
  {
    key: "created_at",
    header: "Creado",
    render: (c) => date(c.created_at),
  },
  {
    key: "activo",
    header: "Estado",
    render: (c) =>
      c.activo ? (
        <Badge variant="success">Activo</Badge>
      ) : (
        <Badge variant="danger">Inactivo</Badge>
      ),
  },
];

/* ── Page ──────────────────────────────────────────────────────────── */

export default function ClientesPage() {
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const { page, pageSize, setPage, resetPage } = usePagination(20);
  const [sortKey, setSortKey] = useState<string>("nombre");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");

  /* Modal state */
  const [modalOpen, setModalOpen] = useState(false);
  const [editingCliente, setEditingCliente] = useState<ClienteResponse | null>(
    null
  );

  /* Queries */
  const { data, isLoading } = useClientesList({
    search: debouncedSearch || undefined,
    page,
    page_size: pageSize,
  });

  const createMutation = useCreateCliente();
  const updateMutation = useUpdateCliente();
  const deactivateMutation = useDeactivateCliente();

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

  /* Open modal for create */
  const openCreate = useCallback(() => {
    setEditingCliente(null);
    setModalOpen(true);
  }, []);

  /* Open modal for edit */
  const openEdit = useCallback((cliente: ClienteResponse) => {
    setEditingCliente(cliente);
    setModalOpen(true);
  }, []);

  const closeModal = useCallback(() => {
    setModalOpen(false);
    setEditingCliente(null);
  }, []);

  const handleSubmit = useCallback(
    async (formData: ClienteFormData) => {
      if (editingCliente) {
        await updateMutation.mutateAsync({
          id: editingCliente.id,
          data: formData,
        });
      } else {
        // `sucursal_id` is omitted on purpose — the backend resolves the
        // seeded default branch server-side.
        await createMutation.mutateAsync(formData);
      }
      closeModal();
    },
    [editingCliente, createMutation, updateMutation, closeModal]
  );

  const handleDeactivate = useCallback(
    async (id: string) => {
      if (window.confirm("¿Desactivar este cliente?")) {
        await deactivateMutation.mutateAsync(id);
      }
    },
    [deactivateMutation]
  );

  const sortedData = data?.items
    ? [...data.items].sort((a, b) => {
        const aVal = String(a[sortKey as keyof ClienteResponse] ?? "");
        const bVal = String(b[sortKey as keyof ClienteResponse] ?? "");
        const cmp = aVal.localeCompare(bVal, "es");
        return sortDir === "asc" ? cmp : -cmp;
      })
    : [];

  return (
    <div>
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Clientes</h1>
          <p className="mt-1 text-sm text-gray-500">
            Gestión de clientes activos e inactivos.
          </p>
        </div>
        <Button onClick={openCreate}>+ Nuevo cliente</Button>
      </div>

      {/* Search */}
      <div className="mb-4">
        <Input
          placeholder="Buscar por nombre o documento..."
          value={search}
          onChange={handleSearchChange}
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
        emptyMessage="No se encontraron clientes."
        keyExtractor={(c) => c.id}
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
        title={editingCliente ? "Editar cliente" : "Nuevo cliente"}
        size="lg"
      >
        <ClienteForm
          cliente={editingCliente}
          onSubmit={handleSubmit}
          onCancel={closeModal}
          isSubmitting={createMutation.isPending || updateMutation.isPending}
        />
      </Modal>
    </div>
  );
}
