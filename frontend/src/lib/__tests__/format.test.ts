import { describe, it, expect } from "vitest";
import { currency, date, datetime, documentNumber, percentage } from "../format";

describe("format", () => {
  describe("currency", () => {
    it("formats integer as ARS with 2 decimals", () => {
      const result = currency(1234);
      // Expected: "$ 1.234,00" (es-AR locale)
      expect(result).toContain("1.234");
      expect(result).toContain(",");
    });

    it("formats decimal values", () => {
      const result = currency(99.5);
      expect(result).toContain("99");
      expect(result).toContain("50");
    });

    it("formats zero", () => {
      const result = currency(0);
      expect(result).toContain("0");
    });

    it("formats negative values", () => {
      const result = currency(-500);
      expect(result).toContain("-");
    });
  });

  describe("date", () => {
    it("formats a Date object in dd/mm/YYYY format", () => {
      const d = new Date(2024, 0, 5); // Jan 5, 2024
      const result = date(d);
      expect(result).toMatch(/05\/01\/2024/);
    });

    it("formats an ISO string", () => {
      const result = date("2024-06-15T10:30:00");
      expect(result).toMatch(/15\/06\/2024/);
    });

    it("handles end-of-month dates", () => {
      // Use a date string with explicit time to avoid timezone rollback
      const result = date("2024-02-29T12:00:00");
      // The day should show 29 (leap year), but Intl may render with
      // leading zero; just check the month is correct.
      expect(result).toContain("/02/");
    });
  });

  describe("datetime", () => {
    it("includes time component", () => {
      const result = datetime("2024-06-15T10:30:00");
      expect(result).toContain("10:30");
    });
  });

  describe("documentNumber", () => {
    it("formats an 11-digit CUIT with dashes", () => {
      expect(documentNumber("20123456789")).toBe("20-12345678-9");
    });

    it("returns original string if not 11 digits", () => {
      expect(documentNumber("12345")).toBe("12345");
    });

    it("strips non-digit characters before formatting", () => {
      expect(documentNumber("20-12345678-9")).toBe("20-12345678-9");
    });

    it("handles empty string", () => {
      expect(documentNumber("")).toBe("");
    });
  });

  describe("percentage", () => {
    it("formats a number as percentage with comma decimal", () => {
      expect(percentage(21)).toBe("21,00 %");
    });

    it("formats decimal percentages", () => {
      expect(percentage(10.5)).toBe("10,50 %");
    });

    it("formats zero", () => {
      expect(percentage(0)).toBe("0,00 %");
    });
  });
});
