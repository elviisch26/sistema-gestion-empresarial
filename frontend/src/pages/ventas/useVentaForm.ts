import { useState, useCallback, useMemo } from "react";

/* ── Types ──────────────────────────────────────────────────────────── */

export interface LineItem {
  id: string;
  producto_id: string;
  producto_nombre: string;
  cantidad: number;
  precio_unitario: number;
  iva_porcentaje: number;
}

export interface PagoItem {
  id: string;
  monto: number;
  metodo_pago: string;
}

export interface VentaFormState {
  cliente_id: string;
  items: LineItem[];
  pagos: PagoItem[];
}

const METODOS_PAGO = ["efectivo", "tarjeta_debito", "tarjeta_credito", "transferencia", "cheque"];

let nextLineId = 1;
let nextPagoId = 1;

function newLineItem(): LineItem {
  return {
    id: `line-${nextLineId++}`,
    producto_id: "",
    producto_nombre: "",
    cantidad: 1,
    precio_unitario: 0,
    iva_porcentaje: 21,
  };
}

function newPagoItem(): PagoItem {
  return {
    id: `pago-${nextPagoId++}`,
    monto: 0,
    metodo_pago: "efectivo",
  };
}

/** Round to 2 decimals, mirroring the backend's Decimal(0.01) rounding. */
function round2(n: number): number {
  return Math.round((n + Number.EPSILON) * 100) / 100;
}

export function resetLineItemCounters() {
  nextLineId = 1;
  nextPagoId = 1;
}

/* ── Hook ──────────────────────────────────────────────────────────── */

export function useVentaForm(initialClienteId?: string) {
  const [form, setForm] = useState<VentaFormState>({
    cliente_id: initialClienteId ?? "",
    items: [newLineItem()],
    pagos: [newPagoItem()],
  });

  /* ── Item totals ──────────────────────────────────────────────── */

  const lineTotals = useMemo(() => {
    return form.items.map((item) => {
      // Backend math (app.productos.service.calcular_iva): precio_unitario
      // is the final IVA-inclusive price; IVA portion = total - total/(1+pct).
      const total_linea = round2(item.cantidad * item.precio_unitario);
      const iva_unit = round2(
        item.precio_unitario -
          item.precio_unitario / (1 + item.iva_porcentaje / 100)
      );
      const iva_monto = round2(iva_unit * item.cantidad);
      return {
        subtotal: round2(total_linea - iva_monto),
        iva_monto,
        total_linea,
      };
    });
  }, [form.items]);

  const subtotalSinIVA = useMemo(
    () => lineTotals.reduce((sum, lt) => sum + lt.subtotal, 0),
    [lineTotals]
  );

  const ivaTotal = useMemo(
    () => lineTotals.reduce((sum, lt) => sum + lt.iva_monto, 0),
    [lineTotals]
  );

  const totalConIVA = useMemo(
    () => lineTotals.reduce((sum, lt) => sum + lt.total_linea, 0),
    [lineTotals]
  );

  const totalPagos = useMemo(
    () => form.pagos.reduce((sum, p) => sum + p.monto, 0),
    [form.pagos]
  );

  /* ── Validation ───────────────────────────────────────────────── */

  const validationErrors = useMemo(() => {
    const errors: string[] = [];

    if (!form.cliente_id) errors.push("Debe seleccionar un cliente.");

    if (form.items.length === 0) errors.push("Debe agregar al menos un item.");

    form.items.forEach((item, i) => {
      if (!item.producto_id) errors.push(`Item ${i + 1}: debe seleccionar un producto.`);
      if (item.cantidad < 1) errors.push(`Item ${i + 1}: la cantidad debe ser al menos 1.`);
      if (item.precio_unitario <= 0) errors.push(`Item ${i + 1}: el precio debe ser mayor a 0.`);
    });

    if (form.pagos.length === 0) errors.push("Debe agregar al menos un pago.");

    form.pagos.forEach((pago, i) => {
      if (pago.monto <= 0) errors.push(`Pago ${i + 1}: el monto debe ser mayor a 0.`);
      if (!pago.metodo_pago) errors.push(`Pago ${i + 1}: seleccione un método de pago.`);
    });

    // Items total must match pagos sum
    if (form.items.length > 0 && form.pagos.length > 0) {
      const diff = Math.abs(totalPagos - totalConIVA);
      if (diff > 0.01) {
        errors.push(
          `La suma de los pagos ($${totalPagos.toFixed(2)}) debe coincidir con el total ($${totalConIVA.toFixed(2)}).`
        );
      }
    }

    return errors;
  }, [form, totalConIVA, totalPagos]);

  const isValid = validationErrors.length === 0;

  /* ── Item handlers ────────────────────────────────────────────── */

  const addItem = useCallback(() => {
    setForm((prev) => ({ ...prev, items: [...prev.items, newLineItem()] }));
  }, []);

  const removeItem = useCallback((id: string) => {
    setForm((prev) => ({
      ...prev,
      items: prev.items.filter((i) => i.id !== id),
    }));
  }, []);

  const updateItem = useCallback(
    (id: string, patch: Partial<LineItem>) => {
      setForm((prev) => ({
        ...prev,
        items: prev.items.map((i) => (i.id === id ? { ...i, ...patch } : i)),
      }));
    },
    []
  );

  /* ── Pago handlers ────────────────────────────────────────────── */

  const addPago = useCallback(() => {
    setForm((prev) => ({ ...prev, pagos: [...prev.pagos, newPagoItem()] }));
  }, []);

  const removePago = useCallback((id: string) => {
    setForm((prev) => ({
      ...prev,
      pagos: prev.pagos.filter((p) => p.id !== id),
    }));
  }, []);

  const updatePago = useCallback(
    (id: string, patch: Partial<PagoItem>) => {
      setForm((prev) => ({
        ...prev,
        pagos: prev.pagos.map((p) => (p.id === id ? { ...p, ...patch } : p)),
      }));
    },
    []
  );

  /* ── Cliente handler ──────────────────────────────────────────── */

  const setCliente = useCallback((cliente_id: string) => {
    setForm((prev) => ({ ...prev, cliente_id }));
  }, []);

  /* ── Reset ────────────────────────────────────────────────────── */

  const resetForm = useCallback(() => {
    setForm({
      cliente_id: "",
      items: [newLineItem()],
      pagos: [newPagoItem()],
    });
  }, []);

  /** Build the API-ready payload from current state.
   *
   *  `sucursal_id` is intentionally NOT sent: the backend resolves the
   *  seeded default branch server-side when it is omitted.
   */
  const buildPayload = useCallback(() => {
    return {
      cliente_id: form.cliente_id,
      items: form.items.map((i) => ({
        producto_id: i.producto_id,
        cantidad: i.cantidad,
        precio_unitario: i.precio_unitario,
        iva_porcentaje: i.iva_porcentaje,
      })),
      pagos: form.pagos.map((p) => ({
        monto: p.monto,
        metodo_pago: p.metodo_pago,
      })),
    };
  }, [form]);

  return {
    form,
    setCliente,
    items: form.items,
    pagos: form.pagos,
    addItem,
    removeItem,
    updateItem,
    addPago,
    removePago,
    updatePago,
    lineTotals,
    subtotalSinIVA,
    ivaTotal,
    totalConIVA,
    totalPagos,
    validationErrors,
    isValid,
    resetForm,
    buildPayload,
    /** Available payment methods. */
    METODOS_PAGO,
  };
}
