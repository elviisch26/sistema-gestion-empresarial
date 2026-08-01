import { describe, it, expect } from "vitest";
import { productoSchema } from "../ProductoForm";

describe("productoSchema", () => {
  const validData = {
    codigo_sku: "PROD-001",
    nombre: "Producto de prueba",
    precio: 100,
    iva_porcentaje: 21,
    categoria_id: "cat-1",
  };

  describe("valid data", () => {
    it("accepts a complete valid producto", () => {
      const result = productoSchema.safeParse(validData);
      expect(result.success).toBe(true);
    });

    it("accepts 5% IVA", () => {
      const result = productoSchema.safeParse({
        ...validData,
        iva_porcentaje: 5,
      });
      expect(result.success).toBe(true);
    });

    it("accepts 10.5% IVA", () => {
      const result = productoSchema.safeParse({
        ...validData,
        iva_porcentaje: 10.5,
      });
      expect(result.success).toBe(true);
    });

    it("coerces string precio to number", () => {
      const result = productoSchema.safeParse({
        ...validData,
        precio: "99.99",
      });
      expect(result.success).toBe(true);
      if (result.success) expect(result.data.precio).toBe(99.99);
    });
  });

  describe("required fields", () => {
    it("rejects empty codigo_sku", () => {
      const result = productoSchema.safeParse({ ...validData, codigo_sku: "" });
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.error.issues[0].path).toContain("codigo_sku");
      }
    });

    it("rejects empty nombre", () => {
      const result = productoSchema.safeParse({ ...validData, nombre: "" });
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.error.issues[0].path).toContain("nombre");
      }
    });

    it("rejects empty categoria_id", () => {
      const result = productoSchema.safeParse({
        ...validData,
        categoria_id: "",
      });
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.error.issues[0].path).toContain("categoria_id");
      }
    });
  });

  describe("price validation", () => {
    it("rejects precio = 0", () => {
      const result = productoSchema.safeParse({ ...validData, precio: 0 });
      expect(result.success).toBe(false);
    });

    it("rejects negative precio", () => {
      const result = productoSchema.safeParse({ ...validData, precio: -10 });
      expect(result.success).toBe(false);
    });

    it("rejects non-numeric precio string", () => {
      const result = productoSchema.safeParse({
        ...validData,
        precio: "abc",
      });
      expect(result.success).toBe(false);
    });
  });

  describe("IVA validation", () => {
    it("rejects iva_porcentaje below 0", () => {
      const result = productoSchema.safeParse({
        ...validData,
        iva_porcentaje: -1,
      });
      expect(result.success).toBe(false);
    });

    it("rejects iva_porcentaje above 100", () => {
      const result = productoSchema.safeParse({
        ...validData,
        iva_porcentaje: 101,
      });
      expect(result.success).toBe(false);
    });
  });

  describe("edge cases", () => {
    it("rejects codigo_sku exceeding 50 chars", () => {
      const result = productoSchema.safeParse({
        ...validData,
        codigo_sku: "A".repeat(51),
      });
      expect(result.success).toBe(false);
    });

    it("rejects nombre exceeding 200 chars", () => {
      const result = productoSchema.safeParse({
        ...validData,
        nombre: "A".repeat(201),
      });
      expect(result.success).toBe(false);
    });
  });
});
