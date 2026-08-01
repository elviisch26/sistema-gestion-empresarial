import {
  describe,
  it,
  expect,
  beforeAll,
  afterAll,
  afterEach,
  vi,
} from "vitest";
import { http, HttpResponse } from "msw";
import { server } from "../server";

/* ── Mock jwtDecode ────────────────────────────────────────────────── */

vi.mock("jwt-decode", () => ({
  jwtDecode: vi.fn(() => ({
    sub: "user-1",
    iat: Math.floor(Date.now() / 1000) - 100,
    exp: Math.floor(Date.now() / 1000) + 3600,
    type: "access",
  })),
}));

/* ── In-memory stores ──────────────────────────────────────────────── */

const mockKPI = {
  ventas_hoy: 126000,
  ventas_hoy_count: 12,
  ventas_mes: 1250000,
  ventas_mes_count: 145,
  ventas_anio: 8900000,
  total_clientes: 89,
  total_productos: 420,
  stock_bajo: 7,
};

const mockTendencias = [
  { periodo: "2026-07-01", total: 42000, count: 3 },
  { periodo: "2026-07-02", total: 38500, count: 2 },
  { periodo: "2026-07-03", total: 51000, count: 4 },
  { periodo: "2026-07-04", total: 27800, count: 2 },
  { periodo: "2026-07-05", total: 62300, count: 5 },
];

const mockTopProductos = [
  { producto_id: "prod-1", producto_nombre: "Teclado Mecánico", sku: "SKU-001", total_vendido: 45, ingresos_totales: 675000 },
  { producto_id: "prod-2", producto_nombre: "Mouse Inalámbrico", sku: "SKU-002", total_vendido: 38, ingresos_totales: 304000 },
  { producto_id: "prod-3", producto_nombre: "Monitor 24\"", sku: "SKU-003", total_vendido: 22, ingresos_totales: 792000 },
  { producto_id: "prod-4", producto_nombre: "Webcam HD", sku: "SKU-004", total_vendido: 18, ingresos_totales: 144000 },
  { producto_id: "prod-5", producto_nombre: "Hub USB-C", sku: "SKU-005", total_vendido: 15, ingresos_totales: 67500 },
];

/* ── MSW Handlers for Dashboard tests ──────────────────────────────── */

const dashboardHandlers = [
  // GET /api/v1/dashboard/kpi
  http.get("*/api/v1/dashboard/kpi", () => {
    return HttpResponse.json(mockKPI);
  }),

  // GET /api/v1/dashboard/tendencias
  http.get("*/api/v1/dashboard/tendencias", ({ request }) => {
    const url = new URL(request.url);
    const dias = parseInt(url.searchParams.get("dias") ?? "30", 10);
    const agrupacion = url.searchParams.get("agrupacion") ?? "daily";

    // Return filtered data based on params (mostly for interface verification)
    return HttpResponse.json(mockTendencias);
  }),

  // GET /api/v1/dashboard/top-productos
  http.get("*/api/v1/dashboard/top-productos", ({ request }) => {
    const url = new URL(request.url);
    const limite = parseInt(url.searchParams.get("limite") ?? "5", 10);

    return HttpResponse.json(mockTopProductos.slice(0, limite));
  }),
];

/* ── Setup ─────────────────────────────────────────────────────────── */

beforeAll(() => server.listen({ onUnhandledRequest: "bypass" }));
afterEach(() => {
  server.resetHandlers();
  localStorage.clear();
  vi.restoreAllMocks();
});
afterAll(() => server.close());

/* ── Helpers ───────────────────────────────────────────────────────── */

async function setupAuth() {
  const { setTokens } = await import("../../lib/tokenStorage");
  setTokens("valid-access-token", "valid-refresh-token");
}

/* ── Tests ─────────────────────────────────────────────────────────── */

describe("Dashboard KPI and Chart Data (MSW)", () => {
  it("H1: fetches KPI data with correct shape and values", async () => {
    server.use(...dashboardHandlers);
    await setupAuth();

    const { fetchKPI } = await import("../../api/dashboard");

    const kpi = await fetchKPI();

    expect(kpi).toEqual({
      ventas_hoy: 126000,
      ventas_hoy_count: 12,
      ventas_mes: 1250000,
      ventas_mes_count: 145,
      ventas_anio: 8900000,
      total_clientes: 89,
      total_productos: 420,
      stock_bajo: 7,
    });

    // Verify all expected fields are present
    expect(kpi).toHaveProperty("ventas_hoy");
    expect(kpi).toHaveProperty("ventas_hoy_count");
    expect(kpi).toHaveProperty("ventas_mes");
    expect(kpi).toHaveProperty("ventas_mes_count");
    expect(kpi).toHaveProperty("ventas_anio");
    expect(kpi).toHaveProperty("total_clientes");
    expect(kpi).toHaveProperty("total_productos");
    expect(kpi).toHaveProperty("stock_bajo");

    // Type checks
    expect(typeof kpi.ventas_hoy).toBe("number");
    expect(typeof kpi.ventas_hoy_count).toBe("number");
    expect(typeof kpi.ventas_mes).toBe("number");
    expect(typeof kpi.ventas_mes_count).toBe("number");
    expect(typeof kpi.ventas_anio).toBe("number");
    expect(typeof kpi.total_clientes).toBe("number");
    expect(typeof kpi.total_productos).toBe("number");
    expect(typeof kpi.stock_bajo).toBe("number");
  });

  it("fetches trend chart data with correct structure", async () => {
    server.use(...dashboardHandlers);
    await setupAuth();

    const { fetchTendencias } = await import("../../api/dashboard");

    const tendencias = await fetchTendencias({
      agrupacion: "daily",
      dias: 30,
    });

    expect(Array.isArray(tendencias)).toBe(true);
    expect(tendencias.length).toBeGreaterThan(0);

    // Verify structure of each trend point
    tendencias.forEach((point) => {
      expect(point).toHaveProperty("periodo");
      expect(point).toHaveProperty("total");
      expect(point).toHaveProperty("count");
      expect(typeof point.periodo).toBe("string");
      expect(typeof point.total).toBe("number");
      expect(typeof point.count).toBe("number");
    });

    // Verify specific values from our mock
    expect(tendencias[0]).toEqual({ periodo: "2026-07-01", total: 42000, count: 3 });
    expect(tendencias[2]).toEqual({ periodo: "2026-07-03", total: 51000, count: 4 });
  });

  it("fetches top productos with correct ranking and revenue", async () => {
    server.use(...dashboardHandlers);
    await setupAuth();

    const { fetchTopProductos } = await import("../../api/dashboard");

    const top = await fetchTopProductos({ limite: 5 });

    expect(Array.isArray(top)).toBe(true);
    expect(top).toHaveLength(5);

    // Verify structure of each top product
    top.forEach((product) => {
      expect(product).toHaveProperty("producto_id");
      expect(product).toHaveProperty("producto_nombre");
      expect(product).toHaveProperty("sku");
      expect(product).toHaveProperty("total_vendido");
      expect(product).toHaveProperty("ingresos_totales");
      expect(typeof product.producto_nombre).toBe("string");
      expect(typeof product.sku).toBe("string");
      expect(typeof product.total_vendido).toBe("number");
      expect(typeof product.ingresos_totales).toBe("number");
    });

    // First product should be the top seller
    expect(top[0].producto_nombre).toBe("Teclado Mecánico");
    expect(top[0].total_vendido).toBe(45);
    expect(top[0].ingresos_totales).toBe(675000);
  });

  it("respects limite param for top productos", async () => {
    server.use(...dashboardHandlers);
    await setupAuth();

    const { fetchTopProductos } = await import("../../api/dashboard");

    const top3 = await fetchTopProductos({ limite: 3 });
    expect(top3).toHaveLength(3);

    const top1 = await fetchTopProductos({ limite: 1 });
    expect(top1).toHaveLength(1);
    expect(top1[0].producto_nombre).toBe("Teclado Mecánico");
  });

  it("E1: API 500 returns rejected promise for KPI", async () => {
    server.use(
      http.get("*/api/v1/dashboard/kpi", () => {
        return HttpResponse.json(
          { detail: "Internal server error" },
          { status: 500 }
        );
      })
    );
    await setupAuth();

    const { fetchKPI } = await import("../../api/dashboard");

    await expect(fetchKPI()).rejects.toThrow();
  });

  it("can fetch all dashboard data in parallel", async () => {
    server.use(...dashboardHandlers);
    await setupAuth();

    const { fetchKPI, fetchTendencias, fetchTopProductos } = await import(
      "../../api/dashboard"
    );

    const [kpi, tendencias, top] = await Promise.all([
      fetchKPI(),
      fetchTendencias({ agrupacion: "weekly" }),
      fetchTopProductos({ limite: 5 }),
    ]);

    // KPI
    expect(kpi.ventas_hoy).toBe(126000);
    expect(kpi.total_clientes).toBe(89);

    // Tendencias
    expect(tendencias).toHaveLength(5);

    // Top productos
    expect(top).toHaveLength(5);
  });
});
