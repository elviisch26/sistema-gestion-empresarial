import { useState, useEffect, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Badge from "../../components/ui/Badge";
import { useClientesList } from "../../hooks/useClientes";
import { useProductosList } from "../../hooks/useProductos";
import { useCreateVenta } from "../../hooks/useVentas";
import { useVentaForm } from "./useVentaForm";
import { currency } from "../../lib/format";
import { useDebounce } from "../../hooks/useDebounce";

const IVA_OPTIONS = [
  { value: "5", label: "5 %" },
  { value: "10.5", label: "10,5 %" },
  { value: "21", label: "21 %" },
];

const METODO_PAGO_OPTIONS = [
  { value: "efectivo", label: "Efectivo" },
  { value: "tarjeta_debito", label: "Tarjeta de Débito" },
  { value: "tarjeta_credito", label: "Tarjeta de Crédito" },
  { value: "transferencia", label: "Transferencia" },
  { value: "cheque", label: "Cheque" },
];

export default function VentaCreatePage() {
  const navigate = useNavigate();
  const createVenta = useCreateVenta();

  const {
    form,
    items,
    pagos,
    addItem,
    removeItem,
    updateItem,
    addPago,
    removePago,
    updatePago,
    setCliente,
    lineTotals,
    subtotalSinIVA,
    ivaTotal,
    totalConIVA,
    totalPagos,
    validationErrors,
    isValid,
    buildPayload,
    resetForm,
    METODOS_PAGO,
  } = useVentaForm();

  /* ── Cliente search ───────────────────────────────────────────── */
  const [clienteSearch, setClienteSearch] = useState("");
  const debouncedClienteSearch = useDebounce(clienteSearch, 300);
  const { data: clientesData } = useClientesList({
    search: debouncedClienteSearch || undefined,
    page: 1,
    page_size: 50,
  });

  const clienteOptions = useMemo(
    () =>
      (clientesData?.items ?? [])
        .filter((c) => c.activo)
        .map((c) => ({ value: c.id, label: `${c.nombre} — ${c.tipo_doc} ${c.num_doc}` })),
    [clientesData]
  );

  /* ── Producto fetch for items ─────────────────────────────────── */
  const { data: productosData } = useProductosList({ page: 1, page_size: 100 });
  const productos = useMemo(() => productosData?.items ?? [], [productosData]);

  /* ── Submit ────────────────────────────────────────────────────── */

  const [submitError, setSubmitError] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (!isValid) return;
    setSubmitError(null);
    try {
      const payload = buildPayload();
      const result = await createVenta.mutateAsync(payload);
      resetForm();
      navigate(`/ventas/${result.id}`);
    } catch (err) {
      const msg =
        err instanceof Error ? err.message : "Error al crear la venta";
      setSubmitError(msg);
    }
  };

  /* ── Render ────────────────────────────────────────────────────── */

  return (
    <div>
      {/* Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Nueva Venta</h1>
          <p className="mt-1 text-sm text-gray-500">
            Ingrese los productos y pagos de la venta.
          </p>
        </div>
        <Button variant="ghost" onClick={() => navigate("/ventas")}>
          Volver
        </Button>
      </div>

      {/* Cliente selector */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">Cliente</h2>
        <Select
          label="Seleccionar cliente"
          options={clienteOptions}
          placeholder="Busque y seleccione un cliente"
          value={form.cliente_id}
          onChange={(e) => setCliente(e.target.value)}
        />
        <div className="mt-2">
          <Input
            placeholder="Buscar cliente por nombre..."
            value={clienteSearch}
            onChange={(e) => setClienteSearch(e.target.value)}
          />
        </div>
      </div>

      {/* Items section */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-700">Productos</h2>
          <Button variant="secondary" size="sm" onClick={addItem}>
            + Agregar producto
          </Button>
        </div>

        {items.length === 0 && (
          <p className="py-4 text-center text-sm text-gray-400">
            No hay productos agregados.
          </p>
        )}

        {items.map((item, idx) => (
          <div
            key={item.id}
            className="mb-3 rounded-lg border border-gray-100 bg-gray-50 p-3"
          >
            <div className="mb-2 flex items-center justify-between">
              <Badge variant="info">Item {idx + 1}</Badge>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => removeItem(item.id)}
                disabled={items.length <= 1}
              >
                ✕
              </Button>
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-4">
              <Select
                label="Producto"
                options={productos
                  .filter((p) => p.activo)
                  .map((p) => ({
                    value: p.id,
                    label: `${p.nombre} (${currency(p.precio)})`,
                  }))}
                placeholder="Seleccionar"
                value={item.producto_id}
                onChange={(e) => {
                  const prod = productos.find((p) => p.id === e.target.value);
                  updateItem(item.id, {
                    producto_id: e.target.value,
                    producto_nombre: prod?.nombre ?? "",
                    precio_unitario: prod?.precio ?? 0,
                    iva_porcentaje: prod?.iva_porcentaje ?? 21,
                  });
                }}
              />
              <Input
                label="Cantidad"
                type="number"
                min="1"
                value={item.cantidad}
                onChange={(e) =>
                  updateItem(item.id, {
                    cantidad: Math.max(1, parseInt(e.target.value) || 0),
                  })
                }
              />
              <Input
                label="Precio unitario"
                type="number"
                step="0.01"
                min="0"
                value={item.precio_unitario}
                onChange={(e) =>
                  updateItem(item.id, {
                    precio_unitario: parseFloat(e.target.value) || 0,
                  })
                }
              />
              <Select
                label="IVA"
                options={IVA_OPTIONS}
                value={String(item.iva_porcentaje)}
                onChange={(e) =>
                  updateItem(item.id, {
                    iva_porcentaje: parseFloat(e.target.value),
                  })
                }
              />
            </div>

            {/* Line total preview (backend IVA math: precio is IVA-inclusive) */}
            {item.producto_id && (
              <div className="mt-2 text-right text-xs text-gray-500">
                Subtotal (sin IVA):{" "}
                {currency(lineTotals[idx]?.subtotal ?? 0)} | IVA:{" "}
                {currency(lineTotals[idx]?.iva_monto ?? 0)} | Total:{" "}
                {currency(lineTotals[idx]?.total_linea ?? 0)}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Pagos section */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-700">Pagos</h2>
          <Button variant="secondary" size="sm" onClick={addPago}>
            + Agregar pago
          </Button>
        </div>

        {pagos.length === 0 && (
          <p className="py-4 text-center text-sm text-gray-400">
            No hay pagos agregados.
          </p>
        )}

        {pagos.map((pago, idx) => (
          <div
            key={pago.id}
            className="mb-3 grid grid-cols-1 gap-3 rounded-lg border border-gray-100 bg-gray-50 p-3 sm:grid-cols-3"
          >
            <div className="flex items-center justify-between sm:col-span-3">
              <Badge variant="info">Pago {idx + 1}</Badge>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => removePago(pago.id)}
                disabled={pagos.length <= 1}
              >
                ✕
              </Button>
            </div>
            <Input
              label="Monto"
              type="number"
              step="0.01"
              min="0"
              value={pago.monto}
              onChange={(e) =>
                updatePago(pago.id, {
                  monto: parseFloat(e.target.value) || 0,
                })
              }
            />
            <Select
              label="Método de pago"
              options={METODO_PAGO_OPTIONS}
              value={pago.metodo_pago}
              onChange={(e) => updatePago(pago.id, { metodo_pago: e.target.value })}
            />
          </div>
        ))}
      </div>

      {/* Totals summary */}
      <div className="mb-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">Resumen</h2>
        <div className="space-y-1 text-sm text-gray-600">
          <div className="flex justify-between">
            <span>Subtotal (sin IVA):</span>
            <span>{currency(subtotalSinIVA)}</span>
          </div>
          <div className="flex justify-between">
            <span>IVA total:</span>
            <span>{currency(ivaTotal)}</span>
          </div>
          <div className="flex justify-between border-t border-gray-200 pt-1 font-semibold text-gray-900">
            <span>Total:</span>
            <span>{currency(totalConIVA)}</span>
          </div>
          <div className="flex justify-between text-gray-500">
            <span>Total pagos:</span>
            <span>{currency(totalPagos)}</span>
          </div>
          {totalPagos > 0 && (
            <div
              className={`flex justify-between border-t border-gray-200 pt-1 font-semibold ${
                Math.abs(totalPagos - totalConIVA) < 0.01
                  ? "text-green-600"
                  : "text-red-600"
              }`}
            >
              <span>Diferencia:</span>
              <span>{currency(totalPagos - totalConIVA)}</span>
            </div>
          )}
        </div>
      </div>

      {/* Validation errors */}
      {validationErrors.length > 0 && (
        <div className="mb-6 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          <ul className="list-inside list-disc space-y-1">
            {validationErrors.map((err, i) => (
              <li key={i}>{err}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Submit error */}
      {submitError && (
        <div className="mb-6 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {submitError}
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center justify-end gap-3">
        <Button
          variant="ghost"
          onClick={() => navigate("/ventas")}
          disabled={createVenta.isPending}
        >
          Cancelar
        </Button>
        <Button
          onClick={handleSubmit}
          loading={createVenta.isPending}
          disabled={!isValid}
        >
          Crear venta
        </Button>
      </div>
    </div>
  );
}
