import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Button from "../../components/ui/Button";
import Badge from "../../components/ui/Badge";
import Table, { type Column } from "../../components/ui/Table";
import ConfirmDialog from "../../components/ui/ConfirmDialog";
import { useVenta, useAnularVenta } from "../../hooks/useVentas";
import { useFileDownload } from "../../hooks/useFileDownload";
import { currency, datetime, date } from "../../lib/format";
import type { DetalleVenta, Pago } from "../../types/ventas";

/* ── Item columns ──────────────────────────────────────────────────── */

const itemColumns: Column<DetalleVenta>[] = [
  { key: "producto_nombre", header: "Producto" },
  { key: "cantidad", header: "Cant." },
  {
    key: "precio_unitario",
    header: "Precio unit.",
    render: (d) => currency(d.precio_unitario),
  },
  {
    key: "iva_porcentaje",
    header: "IVA",
    render: (d) => `${d.iva_porcentaje} %`,
  },
  {
    key: "subtotal",
    header: "Subtotal",
    render: (d) => currency(d.subtotal),
  },
];

/* ── Pago columns ──────────────────────────────────────────────────── */

const pagoColumns: Column<Pago>[] = [
  {
    key: "metodo_pago",
    header: "Método de pago",
    render: (p) => {
      const labels: Record<string, string> = {
        efectivo: "Efectivo",
        tarjeta_debito: "Tarjeta de Débito",
        tarjeta_credito: "Tarjeta de Crédito",
        transferencia: "Transferencia",
        cheque: "Cheque",
      };
      return labels[p.metodo_pago] ?? p.metodo_pago;
    },
  },
  { key: "monto", header: "Monto", render: (p) => currency(p.monto) },
];

/* ── Page ──────────────────────────────────────────────────────────── */

export default function VentaDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: venta, isLoading } = useVenta(id);
  const anularVenta = useAnularVenta();
  const { download: downloadRecibo, isDownloading: reciboLoading } =
    useFileDownload();

  const [confirmOpen, setConfirmOpen] = useState(false);

  const handleAnular = async () => {
    if (!id) return;
    try {
      await anularVenta.mutateAsync(id);
      setConfirmOpen(false);
    } catch {
      // error handled by mutation
    }
  };

  const handleDownloadRecibo = async () => {
    if (!id) return;
    try {
      await downloadRecibo(`/api/v1/ventas/${id}/recibo`, `recibo-${id}.pdf`);
    } catch {
      // error handled by hook
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  if (!venta) {
    return (
      <div className="py-16 text-center text-gray-500">
        Venta no encontrada.
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-gray-900">
              Venta #{venta.id.slice(0, 8)}
            </h1>
            <Badge
              variant={venta.estado === "activa" ? "success" : "danger"}
            >
              {venta.estado === "activa" ? "Activa" : "Anulada"}
            </Badge>
          </div>
          <p className="mt-1 text-sm text-gray-500">
            Creada el {datetime(venta.created_at)}
          </p>
        </div>
        <div className="flex flex-wrap justify-end gap-2">
          <Button variant="ghost" onClick={() => navigate("/ventas")}>
            Volver
          </Button>
          {venta.estado === "activa" && (
            <>
              <Button
                variant="secondary"
                onClick={handleDownloadRecibo}
                loading={reciboLoading}
              >
                Descargar recibo
              </Button>
              <Button
                variant="danger"
                onClick={() => setConfirmOpen(true)}
                loading={anularVenta.isPending}
              >
                Anular venta
              </Button>
            </>
          )}
        </div>
      </div>

      {/* Cliente info */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-2 text-sm font-semibold text-gray-700">Cliente</h2>
        <p className="text-gray-900">{venta.cliente_nombre}</p>
        <p className="text-xs text-gray-500">ID: {venta.cliente_id}</p>
      </div>

      {/* Items */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">Productos</h2>
        <Table
          columns={itemColumns}
          data={venta.items}
          keyExtractor={(d) => d.id}
        />
      </div>

      {/* Pagos */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">Pagos</h2>
        <Table
          columns={pagoColumns}
          data={venta.pagos}
          keyExtractor={(p) => p.id}
        />
      </div>

      {/* Totals */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">
          Resumen de totales
        </h2>
        <div className="space-y-1 text-sm text-gray-600">
          <div className="flex justify-between">
            <span>Subtotal (sin IVA):</span>
            <span>{currency(venta.total - venta.iva_total)}</span>
          </div>
          <div className="flex justify-between">
            <span>IVA total:</span>
            <span>{currency(venta.iva_total)}</span>
          </div>
          <div className="flex justify-between border-t border-gray-200 pt-1 font-semibold text-gray-900">
            <span>Total:</span>
            <span>{currency(venta.total)}</span>
          </div>
        </div>
      </div>

      {/* Anular confirmation */}
      <ConfirmDialog
        open={confirmOpen}
        title="Anular venta"
        message={
          <p>
            ¿Está seguro de anular esta venta? El stock de los productos será
            restaurado y la venta quedará marcada como <strong>Anulada</strong>.
            Esta acción no se puede deshacer.
          </p>
        }
        confirmLabel="Sí, anular"
        variant="danger"
        loading={anularVenta.isPending}
        onConfirm={handleAnular}
        onCancel={() => setConfirmOpen(false)}
      />
    </div>
  );
}
