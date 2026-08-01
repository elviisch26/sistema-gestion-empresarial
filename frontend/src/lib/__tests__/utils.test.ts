import { describe, it, expect } from "vitest";
import { cn } from "../utils";

describe("cn", () => {
  it("joins class names with clsx", () => {
    expect(cn("px-4", "py-2")).toBe("px-4 py-2");
  });

  it("handles conditional classes (falsy values omitted)", () => {
    const result = cn("base", false && "hidden", undefined, null, "visible");
    expect(result).toBe("base visible");
  });

  it("resolves Tailwind conflicts — last value wins", () => {
    expect(cn("px-4", "px-2")).toBe("px-2");
  });

  it("handles complex conflict patterns", () => {
    expect(cn("text-red-500", "text-blue-700")).toBe("text-blue-700");
    // hover:bg-gray-200 uses a variant, bg-white is the base —
    // tailwind-merge keeps both since they don't conflict.
    const result = cn("bg-gray-100", "hover:bg-gray-200", "bg-white");
    expect(result).toContain("bg-white");
    expect(result).toContain("hover:bg-gray-200");
  });

  it("returns empty string for no inputs", () => {
    expect(cn()).toBe("");
  });

  it("handles array inputs", () => {
    expect(cn(["px-4", "py-2"])).toBe("px-4 py-2");
  });

  it("handles object syntax", () => {
    expect(cn({ "font-bold": true, hidden: false })).toBe("font-bold");
  });
});
