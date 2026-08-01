import { describe, it, expect } from "vitest";
import { clienteSchema } from "../ClienteForm";

describe("clienteSchema", () => {
  const validData = {
    nombre: "Juan Pérez",
    email: "juan@example.com",
    telefono: "+54 11 1234-5678",
    tipo_doc: "DNI" as const,
    num_doc: "12345678",
  };

  describe("valid data", () => {
    it("accepts a complete valid cliente", () => {
      const result = clienteSchema.safeParse(validData);
      expect(result.success).toBe(true);
    });

    it("accepts null/empty telefono", () => {
      const result = clienteSchema.safeParse({ ...validData, telefono: null });
      expect(result.success).toBe(true);
      if (result.success) expect(result.data.telefono).toBeNull();
    });

    it("accepts undefined telefono and transforms to null", () => {
      const { telefono, ...rest } = validData;
      const result = clienteSchema.safeParse(rest);
      expect(result.success).toBe(true);
      if (result.success) expect(result.data.telefono).toBeNull();
    });

    it("accepts empty email and transforms to null", () => {
      const result = clienteSchema.safeParse({ ...validData, email: "" });
      expect(result.success).toBe(true);
      if (result.success) expect(result.data.email).toBeNull();
    });

    it("accepts null email (edit path pre-fill) and transforms to null", () => {
      const result = clienteSchema.safeParse({ ...validData, email: null });
      expect(result.success).toBe(true);
      if (result.success) expect(result.data.email).toBeNull();
    });

    it("accepts missing email and transforms to null", () => {
      const { email, ...rest } = validData;
      const result = clienteSchema.safeParse(rest);
      expect(result.success).toBe(true);
      if (result.success) expect(result.data.email).toBeNull();
    });

    it("accepts CUIL and CUIT as tipo_doc", () => {
      const cuil = clienteSchema.safeParse({
        ...validData,
        tipo_doc: "CUIL",
        num_doc: "20-12345678-9",
      });
      expect(cuil.success).toBe(true);

      const cuit = clienteSchema.safeParse({
        ...validData,
        tipo_doc: "CUIT",
        num_doc: "30-12345678-9",
      });
      expect(cuit.success).toBe(true);
    });
  });

  describe("required fields", () => {
    it("rejects empty nombre", () => {
      const result = clienteSchema.safeParse({ ...validData, nombre: "" });
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.error.issues[0].path).toContain("nombre");
      }
    });

    it("rejects empty num_doc", () => {
      const result = clienteSchema.safeParse({ ...validData, num_doc: "" });
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.error.issues[0].path).toContain("num_doc");
      }
    });

    it("rejects missing tipo_doc", () => {
      const { tipo_doc, ...rest } = validData;
      const result = clienteSchema.safeParse(rest);
      expect(result.success).toBe(false);
    });
  });

  describe("email validation", () => {
    it("rejects invalid email format", () => {
      const result = clienteSchema.safeParse({
        ...validData,
        email: "not-an-email",
      });
      expect(result.success).toBe(false);
      if (!result.success) {
        expect(result.error.issues[0].path).toContain("email");
      }
    });

    it("rejects email without domain", () => {
      const result = clienteSchema.safeParse({
        ...validData,
        email: "user@",
      });
      expect(result.success).toBe(false);
    });
  });

  describe("edge cases", () => {
    it("rejects nombre exceeding 120 chars", () => {
      const result = clienteSchema.safeParse({
        ...validData,
        nombre: "A".repeat(121),
      });
      expect(result.success).toBe(false);
    });

    it("rejects invalid tipo_doc value", () => {
      const result = clienteSchema.safeParse({
        ...validData,
        tipo_doc: "PASSPORT",
      });
      expect(result.success).toBe(false);
    });
  });
});
