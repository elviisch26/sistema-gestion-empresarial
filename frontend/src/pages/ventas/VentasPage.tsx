import { useState, useCallback, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import DataTable, { type DataTableColumn } from "../../components/ui/DataTable";
import Pagination from "../../components/ui/Pagination";
import Badge from "../../components/ui/Badge";
import ConfirmDialog from "../../components/ui/ConfirmDialog";
import { usePagination } from "../../hooks/usePagination";
import { useDebounce } from "../../hooks/useDebounce";
import { useVentasList, useAnularVenta } from "../../hooks/useVentas";
import type { VentaResponse } from "../../types/ventas";
import { currency, date } from "../../lib/format";

/* ── Estado options ────────────────────────────────────────────────── */

const estadoOptions = [
  { value: "", label: "Todos" },
  { value: "activa", label: "Activas" },
  { value: "anulada", label: "Anuladas" },
];

/* ── Columns ───────────────────────────────────────────────────────── */

function useColumns(): DataTableColumn<VentaResponse>[] {
  return [
    {
      key: "id",
      header: "N°",
      render: (v) => <span className="font-mono text-xs">{v.id.slice(0, 8)}</span>,
    },
    { key: "cliente_nombre", header: "Cliente", sortable: true },
    {
      key: "total",
      header: "Total",
      sortable: true,
      render: (v) => currency(v.total),
    },
    {
      key: "estado",
      header: "Estado",
      render: (v) =>
        v.estado === "activa" ? (
          <Badge variant="success">Activa</Badge>
        ) : (
          <Badge variant="danger">Anulada</Badge>
        ),
    },
    {
      key: "created_at",
      header: "Fecha",
      sortable: true,
      render: (v) => date(v.created_at),
    },
  ];
}

/* ── Page ──────────────────────────────────────────────────────────── */

export default function VentasPage() {
  const navigate = useNavigate();
  const { page, pageSize, setPage, resetPage } = usePagination(20);

  /* Filters */
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search, 300);
  const [estadoFilter, setEstadoFilter] = useState("");
  const [fechaDesde, setFechaDesde] = useState("");
  const [fechaHasta, setFechaHasta] = useState("");

  /* Sort */
  const [sortKey, setSortKey] = useState<string>("created_at");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");

  /* Anular state */
  const [anularId, setAnularId] = useState<string | null>(null);
  const anularVenta = useAnularVenta();

  /* Query */
  const { data, isLoading } = useVentasList({
    page,
    page_size: pageSize,
    estado: estadoFilter || undefined,
    fecha_desde: fechaDesde || undefined,
    fecha_hasta: fechaHasta || undefined,
  });

  const columns = useColumns();

  /* Handlers */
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

  const handleSearchChange = useCallback(
    (value: string) => {
      setSearch(value);
      // Debounce will handle the reset through useDebounce + effect
    },
    []
  );

  /* Debounced search triggers page reset */
  useEffect(() => {
    resetPage();
  }, [debouncedSearch, resetPage]);

  const handleAnular = async () => {
    if (!anularId) return;
    try {
      await anularVenta.mutateAsync(anularId);
      setAnularId(null);
    } catch {
      // handled by mutation
    }
  };

  const sortedData = data?.items
    ? [...data.items].sort((a, b) => {
        const aVal = String(a[sortKey as keyof VentaResponse] ?? "");
        const bVal = String(b[sortKey as keyof VentaResponse] ?? "");
        const cmp = aVal.localeCompare(bVal, "es");
        return sortDir === "asc" ? cmp : -cmp;
      })
    : [];

  return (
    <div>
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Ventas</h1>
          <p className="mt-1 text-sm text-gray-500">
            Registro y gestión de ventas.
          </p>
        </div>
        <Button onClick={() => navigate("/ventas/nueva")}>
          + Nueva venta
        </Button>
      </div>

      {/* Filters */}
      <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-4">
        <Input
          placeholder="Buscar cliente..."
          value={search}
          onChange={(e) => handleSearchChange(e.target.value)}
        />
        <Select
          options={estadoOptions}
          value={estadoFilter}
          onChange={(e) => {
            setEstadoFilter(e.target.value);
            resetPage();
          }}
        />
        <Input
          type="date"
          label="Desde"
          value={fechaDesde}
          onChange={(e) => {
            setFechaDesde(e.target.value);
            resetPage();
          }}
        />
        <Input
          type="date"
          label="Hasta"
          value={fechaHasta}
          onChange={(e) => {
            setFechaHasta(e.target.value);
            resetPage();
          }}
        />
      </div>

      {/* Table */}
      <DataTable
        columns={columns}
        data={sortedData}
        sortKey={sortKey}
        sortDir={sortDir}
        onSort={handleSort}
        isLoading={isLoading}
        emptyMessage="No se encontraron ventas."
        keyExtractor={(v) => v.id}
        onRowClick={(venta) => navigate(`/ventas/${venta.id}`)}
        actions={(venta) =>
          venta.estado === "activa" ? (
            <Button
              variant="ghost"
              size="sm"
              className="min-h-9"
              onClick={() => setAnularId(venta.id)}
            >
              Anular
            </Button>
          ) : null
        }
      />

      {/* Pagination */}
      {data && (
        <Pagination
          page={data.page}
          totalPages={data.total_pages}
          total={data.total}
          onPageChange={setPage}
        />
      )}

      {/* Anular confirmation */}
      <ConfirmDialog
        open={!!anularId}
        title="Anular venta"
        message={
          <p>
            ¿Está seguro de anular esta venta? El stock se restaurará y quedará
            marcada como <strong>Anulada</strong>.
          </p>
        }
        confirmLabel="Sí, anular"
        variant="danger"
        loading={anularVenta.isPending}
        onConfirm={handleAnular}
        onCancel={() => setAnularId(null)}
      />
    </div>
  );
}
