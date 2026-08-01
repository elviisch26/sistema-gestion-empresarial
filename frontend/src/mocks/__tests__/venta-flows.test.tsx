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

interface MockVenta {
  id: string;
  cliente_id: string;
  cliente_nombre: string;
  items: Array<{
    id: string;
    producto_id: string;
    producto_nombre: string;
    cantidad: number;
    precio_unitario: number;
    subtotal: number;
    iva_porcentaje: number;
  }>;
  pagos: Array<{
    id: string;
    monto: number;
    metodo_pago: string;
  }>;
  total: number;
  iva_total: number;
  estado: "activa" | "anulada";
  created_at: string;
  updated_at: string;
}

let ventas: MockVenta[] = [];
let nextVentaId = 1;
let nextDetalleId = 1;
let nextPagoId = 1;

function resetStores() {
  ventas = [];
  nextVentaId = 1;
  nextDetalleId = 1;
  nextPagoId = 1;
}

/* ── MSW Handlers for Venta tests ──────────────────────────────────── */

const ventaHandlers = [
  // POST /api/v1/ventas
  http.post("*/api/v1/ventas", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;

    const items = (body.items as Array<Record<string, unknown>>) ?? [];
    const pagos = (body.pagos as Array<Record<string, unknown>>) ?? [];

    // Backend IVA math: precio_unitario is IVA-inclusive; subtotal = qty * precio.
    const detalleItems = items.map((item) => {
      const cantidad = item.cantidad as number;
      const precio = item.precio_unitario as number;
      const ivaPct = item.iva_porcentaje as number;
      return {
        id: `det-${nextDetalleId++}`,
        producto_id: item.producto_id as string,
        producto_nombre: `Producto ${item.producto_id}`,
        cantidad,
        precio_unitario: precio,
        subtotal: cantidad * precio,
        iva_porcentaje: ivaPct,
      };
    });

    const ivaTotal = items.reduce((sum, item) => {
      const precio = item.precio_unitario as number;
      const ivaPct = item.iva_porcentaje as number;
      const cantidad = item.cantidad as number;
      const ivaUnit = Math.round((precio - precio / (1 + ivaPct / 100)) * 100) / 100;
      return sum + Math.round(ivaUnit * cantidad * 100) / 100;
    }, 0);

    const pagoItems = pagos.map((p) => ({
      id: `pag-${nextPagoId++}`,
      monto: p.monto as number,
      metodo_pago: p.metodo_pago as string,
    }));

    const newVenta: MockVenta = {
      id: `venta-${nextVentaId++}`,
      cliente_id: body.cliente_id as string,
      cliente_nombre: `Cliente ${body.cliente_id}`,
      items: detalleItems,
      pagos: pagoItems,
      total: detalleItems.reduce((s, d) => s + d.subtotal, 0),
      iva_total: ivaTotal,
      estado: "activa",
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    ventas.push(newVenta);
    return HttpResponse.json(newVenta, { status: 201 });
  }),

  // GET /api/v1/ventas
  http.get("*/api/v1/ventas", ({ request }) => {
    const url = new URL(request.url);
    const estado = url.searchParams.get("estado");
    const page = parseInt(url.searchParams.get("page") ?? "1", 10);
    const pageSize = parseInt(url.searchParams.get("page_size") ?? "20", 10);

    let filtered = ventas;
    if (estado) {
      filtered = filtered.filter((v) => v.estado === estado);
    }

    const total = filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / pageSize));
    const start = (page - 1) * pageSize;
    const items = filtered.slice(start, start + pageSize);

    return HttpResponse.json({
      items,
      total,
      page,
      page_size: pageSize,
      total_pages: totalPages,
    });
  }),

  // GET /api/v1/ventas/:id
  http.get("*/api/v1/ventas/:id", ({ params }) => {
    const venta = ventas.find((v) => v.id === params.id);
    if (!venta)
      return HttpResponse.json({ detail: "Not found" }, { status: 404 });
    return HttpResponse.json(venta);
  }),

  // POST /api/v1/ventas/:id/anular
  http.post("*/api/v1/ventas/:id/anular", ({ params }) => {
    const idx = ventas.findIndex((v) => v.id === params.id);
    if (idx === -1)
      return HttpResponse.json({ detail: "Not found" }, { status: 404 });

    ventas[idx] = {
      ...ventas[idx],
      estado: "anulada",
      updated_at: new Date().toISOString(),
    };
    return HttpResponse.json(ventas[idx]);
  }),
];

/* ── Setup ─────────────────────────────────────────────────────────── */

beforeAll(() => server.listen({ onUnhandledRequest: "bypass" }));
afterEach(() => {
  server.resetHandlers();
  resetStores();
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

describe("Venta CRUD Flow (MSW)", () => {
  it("H1: creates venta with items + pagos → list includes it → fetch by id has correct totals", async () => {
    server.use(...ventaHandlers);
    await setupAuth();

    const { createVenta, fetchVentas, fetchVenta } = await import(
      "../../api/ventas"
    );

    // Create venta with 2 items + 1 pago
    const created = await createVenta({
      cliente_id: "cliente-1",
      items: [
        {
          producto_id: "prod-1",
          cantidad: 2,
          precio_unitario: 100,
          iva_porcentaje: 21,
        },
        {
          producto_id: "prod-2",
          cantidad: 1,
          precio_unitario: 500,
          iva_porcentaje: 10.5,
        },
      ],
      pagos: [
        {
          monto: 742,
          metodo_pago: "efectivo",
        },
      ],
    });

    // Verify created venta structure
    expect(created.id).toBeTruthy();
    expect(created.cliente_id).toBe("cliente-1");
    expect(created.estado).toBe("activa");
    expect(created.items).toHaveLength(2);
    expect(created.pagos).toHaveLength(1);

    // Item 1: 2 * 100 = 200 subtotal (precio is IVA-inclusive), IVA = 34.72
    expect(created.items[0].subtotal).toBe(200);

    // Item 2: 1 * 500 = 500 subtotal, IVA = 47.51
    expect(created.items[1].subtotal).toBe(500);

    // Total: 200 + 500 = 700, IVA = 34.72 + 47.51 = 82.23
    expect(created.iva_total).toBeCloseTo(82.23, 2);
    expect(created.total).toBe(700);

    // Verify pago
    expect(created.pagos[0].monto).toBe(742);
    expect(created.pagos[0].metodo_pago).toBe("efectivo");

    // List — should include the new venta
    const list = await fetchVentas({ page: 1, page_size: 20 });
    expect(list.items).toHaveLength(1);
    expect(list.total).toBe(1);

    // Fetch by ID — verify detail matches
    const detail = await fetchVenta(created.id);
    expect(detail.id).toBe(created.id);
    expect(detail.items).toHaveLength(2);
    expect(detail.pagos).toHaveLength(1);
    expect(detail.total).toBe(700);
  });

  it("filters list by estado", async () => {
    server.use(...ventaHandlers);
    await setupAuth();

    const { createVenta, fetchVentas } = await import("../../api/ventas");

    // Create an active venta
    await createVenta({
      cliente_id: "cliente-1",
      items: [
        {
          producto_id: "prod-1",
          cantidad: 1,
          precio_unitario: 100,
          iva_porcentaje: 21,
        },
      ],
      pagos: [{ monto: 121, metodo_pago: "efectivo" }],
    });

    // List active should have 1
    const activeList = await fetchVentas({ estado: "activa" });
    expect(activeList.items).toHaveLength(1);

    // List anulada should have 0
    const anuladaList = await fetchVentas({ estado: "anulada" });
    expect(anuladaList.items).toHaveLength(0);
  });

  it("E1: anula venta → estado changes to anulada", async () => {
    server.use(...ventaHandlers);
    await setupAuth();

    const { createVenta, anularVenta, fetchVenta } = await import(
      "../../api/ventas"
    );

    const created = await createVenta({
      cliente_id: "cliente-1",
      items: [
        {
          producto_id: "prod-1",
          cantidad: 1,
          precio_unitario: 100,
          iva_porcentaje: 21,
        },
      ],
      pagos: [{ monto: 121, metodo_pago: "efectivo" }],
    });

    expect(created.estado).toBe("activa");

    // Anular
    const anulada = await anularVenta(created.id);
    expect(anulada.estado).toBe("anulada");

    // Verify via fetch
    const fetched = await fetchVenta(created.id);
    expect(fetched.estado).toBe("anulada");
  });

  it("E2: stock insuficiente returns 409 Conflict", async () => {
    server.use(
      // Override MUST come first for MSW to match it
      http.post("*/api/v1/ventas", async () => {
        return HttpResponse.json(
          { detail: "Stock insuficiente para el producto prod-3" },
          { status: 409 }
        );
      }),
      ...ventaHandlers
    );
    await setupAuth();

    const { createVenta } = await import("../../api/ventas");

    await expect(
      createVenta({
        cliente_id: "cliente-1",
        items: [
          {
            producto_id: "prod-3", // product that has no stock
            cantidad: 999,
            precio_unitario: 100,
            iva_porcentaje: 21,
          },
        ],
        pagos: [{ monto: 99999, metodo_pago: "efectivo" }],
      })
    ).rejects.toThrow();
  });
});
