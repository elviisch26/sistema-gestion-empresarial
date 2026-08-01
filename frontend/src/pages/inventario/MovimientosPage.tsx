import { useState } from "react";
import Table, { type Column } from "../../components/ui/Table";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import { usePagination } from "../../hooks/usePagination";
import { useMovimientosList } from "../../hooks/useInventario";
import type { Movimiento } from "../../types/inventario";
import { datetime } from "../../lib/format";

/* ── Columns ───────────────────────────────────────────────────────── */

const columns: Column<Movimiento>[] = [
  { key: "producto_nombre", header: "Producto" },
  {
    key: "tipo",
    header: "Tipo",
    render: (m) =>
      m.tipo === "entrada" ? (
        <Badge variant="success">Entrada</Badge>
      ) : (
        <Badge variant="warning">Salida</Badge>
      ),
  },
  { key: "cantidad", header: "Cantidad" },
  { key: "cantidad_resultante", header: "Stock resultante" },
  { key: "motivo", header: "Motivo" },
  {
    key: "created_at",
    header: "Fecha",
    render: (m) => datetime(m.created_at),
  },
];

/* ── Props ─────────────────────────────────────────────────────────── */

interface MovimientosPageProps {
  productoId?: string;
}

/* ── Page ──────────────────────────────────────────────────────────── */

export default function MovimientosPage({
  productoId,
}: MovimientosPageProps) {
  const [search, setSearch] = useState("");
  const { page, pageSize, setPage } = usePagination(20);

  const { data, isLoading } = useMovimientosList({
    producto_id: productoId || undefined,
    page,
    page_size: pageSize,
  });

  const movimientos = data?.items ?? [];

  return (
    <div>
      {/* Search */}
      {!productoId && (
        <div className="mb-4">
          <Input
            placeholder="Buscar por producto..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      )}

      <Table
        columns={columns}
        data={movimientos}
        isLoading={isLoading}
        emptyMessage="No hay movimientos registrados."
        keyExtractor={(m) => m.id}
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
    </div>
  );
}
