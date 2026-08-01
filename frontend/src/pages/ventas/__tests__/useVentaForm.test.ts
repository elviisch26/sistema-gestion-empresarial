import { describe, it, expect, beforeEach } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useVentaForm, resetLineItemCounters } from "../useVentaForm";

describe("useVentaForm", () => {
  beforeEach(() => {
    resetLineItemCounters();
  });

  describe("initial state", () => {
    it("starts with one empty line item and one empty pago", () => {
      const { result } = renderHook(() => useVentaForm());

      expect(result.current.items).toHaveLength(1);
      expect(result.current.pagos).toHaveLength(1);
      expect(result.current.form.cliente_id).toBe("");
    });

    it("starts with zero totals", () => {
      const { result } = renderHook(() => useVentaForm());

      expect(result.current.subtotalSinIVA).toBe(0);
      expect(result.current.ivaTotal).toBe(0);
      expect(result.current.totalConIVA).toBe(0);
      expect(result.current.totalPagos).toBe(0);
    });

    it("accepts an initial cliente_id", () => {
      const { result } = renderHook(() => useVentaForm("cliente-1"));

      expect(result.current.form.cliente_id).toBe("cliente-1");
    });
  });

  describe("line item calculations", () => {
    it("calculates subtotal, IVA, and total for a single item", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          producto_nombre: "Test Product",
          cantidad: 2,
          precio_unitario: 100,
          iva_porcentaje: 21,
        });
      });

      // Backend math: precio is IVA-inclusive (total = qty * precio).
      // IVA per unit = round2(100 - 100/1.21) = 17.36, x2 = 34.72.
      expect(result.current.lineTotals[0].total_linea).toBe(200);
      expect(result.current.lineTotals[0].iva_monto).toBe(34.72);
      expect(result.current.lineTotals[0].subtotal).toBe(165.28);
      expect(result.current.subtotalSinIVA).toBe(165.28);
      expect(result.current.ivaTotal).toBe(34.72);
      expect(result.current.totalConIVA).toBe(200);
    });

    it("calculates totals across multiple items", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 3,
          precio_unitario: 50,
          iva_porcentaje: 10.5,
        });
      });

      act(() => {
        result.current.addItem();
      });

      act(() => {
        result.current.updateItem(result.current.items[1].id, {
          producto_id: "prod-2",
          cantidad: 1,
          precio_unitario: 200,
          iva_porcentaje: 21,
        });
      });

      // Item 1: total 150, IVA = 4.75 * 3 = 14.25, base = 135.75
      // Item 2: total 200, IVA = 34.71, base = 165.29
      expect(result.current.subtotalSinIVA).toBeCloseTo(301.04, 2);
      expect(result.current.ivaTotal).toBeCloseTo(48.96, 2);
      expect(result.current.totalConIVA).toBeCloseTo(350, 2);
    });

    it("handles zero quantity gracefully", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 0,
          precio_unitario: 100,
          iva_porcentaje: 21,
        });
      });

      expect(result.current.subtotalSinIVA).toBe(0);
      expect(result.current.ivaTotal).toBe(0);
      expect(result.current.totalConIVA).toBe(0);
    });
  });

  describe("adding and removing items", () => {
    it("adds a new line item", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.addItem();
      });

      expect(result.current.items).toHaveLength(2);
      expect(result.current.items[1].producto_id).toBe("");
      expect(result.current.items[1].cantidad).toBe(1);
    });

    it("removes a line item", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.addItem();
      });

      expect(result.current.items).toHaveLength(2);

      act(() => {
        result.current.removeItem(result.current.items[1].id);
      });

      expect(result.current.items).toHaveLength(1);
    });

    it("adds and removes pagos", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.addPago();
      });

      expect(result.current.pagos).toHaveLength(2);

      act(() => {
        result.current.removePago(result.current.pagos[1].id);
      });

      expect(result.current.pagos).toHaveLength(1);
    });
  });

  describe("payment validation", () => {
    it("validates pagos must equal total", () => {
      const { result } = renderHook(() => useVentaForm());

      // Set up an item worth $242
      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 2,
          precio_unitario: 100,
          iva_porcentaje: 21,
        });
      });

      // Set up a pago that's too low
      act(() => {
        result.current.updatePago(result.current.pagos[0].id, {
          monto: 100,
          metodo_pago: "efectivo",
        });
      });

      expect(result.current.isValid).toBe(false);
      expect(
        result.current.validationErrors.some((e) => e.includes("pagos"))
      ).toBe(true);
    });

    it("passes validation when pagos match total", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.setCliente("cliente-1");
      });

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 2,
          precio_unitario: 100,
          iva_porcentaje: 21,
        });
      });

      // Total (IVA-inclusive) is 200, set pago to match
      act(() => {
        result.current.updatePago(result.current.pagos[0].id, {
          monto: 200,
          metodo_pago: "efectivo",
        });
      });

      expect(result.current.isValid).toBe(true);
      expect(result.current.validationErrors).toHaveLength(0);
    });
  });

  describe("validation errors", () => {
    it("requires a cliente", () => {
      const { result } = renderHook(() => useVentaForm());

      expect(
        result.current.validationErrors.some((e) => e.includes("cliente"))
      ).toBe(true);
    });

    it("reports empty items error when all items removed", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.removeItem(result.current.items[0].id);
      });

      expect(
        result.current.validationErrors.some((e) => e.includes("al menos un item"))
      ).toBe(true);
    });

    it("reports missing producto_id", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.setCliente("cliente-1");
      });

      act(() => {
        result.current.updatePago(result.current.pagos[0].id, {
          monto: 100,
          metodo_pago: "efectivo",
        });
      });

      // Item exists but has no producto_id
      expect(
        result.current.validationErrors.some((e) => e.includes("seleccionar un producto"))
      ).toBe(true);
    });

    it("validates item cantidad >= 1", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 0,
          precio_unitario: 100,
        });
      });

      expect(
        result.current.validationErrors.some((e) => e.includes("cantidad"))
      ).toBe(true);
    });

    it("validates precio_unitario > 0", () => {
      const { result } = renderHook(() => useVentaForm());

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 1,
          precio_unitario: 0,
        });
      });

      expect(
        result.current.validationErrors.some((e) => e.includes("precio"))
      ).toBe(true);
    });
  });

  describe("buildPayload", () => {
    it("returns the correct API payload", () => {
      const { result } = renderHook(() => useVentaForm("cliente-1"));

      act(() => {
        result.current.updateItem(result.current.items[0].id, {
          producto_id: "prod-1",
          cantidad: 2,
          precio_unitario: 100,
          iva_porcentaje: 21,
        });
      });

      act(() => {
        result.current.updatePago(result.current.pagos[0].id, {
          monto: 200,
          metodo_pago: "efectivo",
        });
      });

      const payload = result.current.buildPayload();

      expect(payload.cliente_id).toBe("cliente-1");
      // sucursal_id is never sent — the backend resolves the default branch.
      expect(payload).not.toHaveProperty("sucursal_id");
      expect(payload.items).toHaveLength(1);
      expect(payload.items[0]).toEqual({
        producto_id: "prod-1",
        cantidad: 2,
        precio_unitario: 100,
        iva_porcentaje: 21,
      });
      expect(payload.pagos).toHaveLength(1);
      expect(payload.pagos[0]).toEqual({
        monto: 200,
        metodo_pago: "efectivo",
      });
    });
  });

  describe("resetForm", () => {
    it("resets to initial state with cleared counters", () => {
      const { result } = renderHook(() => useVentaForm("cliente-1"));

      act(() => {
        result.current.addItem();
        result.current.addPago();
      });

      act(() => {
        result.current.resetForm();
      });

      expect(result.current.form.cliente_id).toBe("");
      expect(result.current.items).toHaveLength(1);
      expect(result.current.pagos).toHaveLength(1);
      expect(result.current.totalConIVA).toBe(0);
    });
  });
});
