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

interface MockCliente {
  id: string;
  nombre: string;
  email: string | null;
  telefono: string | null;
  tipo_doc: string;
  num_doc: string;
  sucursal_id: string;
  activo: boolean;
  created_at: string;
  updated_at: string;
}

interface MockCategoria {
  id: string;
  nombre: string;
  descripcion: string | null;
  activo: boolean;
}

interface MockProducto {
  id: string;
  codigo_sku: string;
  nombre: string;
  precio: number;
  iva_porcentaje: number;
  categoria_id: string;
  categoria_nombre: string;
  activo: boolean;
  created_at: string;
  updated_at: string;
}

let clientes: MockCliente[] = [];
let categorias: MockCategoria[] = [];
let productos: MockProducto[] = [];
let nextClienteId = 1;
let nextCategoriaId = 1;
let nextProductoId = 1;

function resetStores() {
  clientes = [];
  categorias = [];
  productos = [];
  nextClienteId = 1;
  nextCategoriaId = 1;
  nextProductoId = 1;
}

/* ── MSW Handlers for CRUD tests ───────────────────────────────────── */

const crudHandlers = [
  /* ── Clientes ─────────────────────────────────────────────────────── */

  // GET /api/v1/clientes
  http.get("*/api/v1/clientes", ({ request }) => {
    const url = new URL(request.url);
    const search = url.searchParams.get("search")?.toLowerCase() ?? "";
    const page = parseInt(url.searchParams.get("page") ?? "1", 10);
    const pageSize = parseInt(url.searchParams.get("page_size") ?? "20", 10);

    let filtered = clientes.filter(
      (c) =>
        c.nombre.toLowerCase().includes(search) ||
        c.num_doc.includes(search)
    );

    const total = filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / pageSize));
    const start = (page - 1) * pageSize;
    const items = filtered.slice(start, start + pageSize);

    return HttpResponse.json({ items, total, page, page_size: pageSize, total_pages: totalPages });
  }),

  // POST /api/v1/clientes
  http.post("*/api/v1/clientes", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const newCliente: MockCliente = {
      id: `cliente-${nextClienteId++}`,
      nombre: body.nombre as string,
      email: (body.email as string | null) ?? null,
      telefono: (body.telefono as string) ?? null,
      tipo_doc: body.tipo_doc as string,
      num_doc: body.num_doc as string,
      sucursal_id: (body.sucursal_id as string) ?? "sucursal-1",
      activo: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    clientes.push(newCliente);
    return HttpResponse.json(newCliente, { status: 201 });
  }),

  // PUT /api/v1/clientes/:id
  http.put("*/api/v1/clientes/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const idx = clientes.findIndex((c) => c.id === params.id);
    if (idx === -1) return HttpResponse.json({ detail: "Not found" }, { status: 404 });

    clientes[idx] = {
      ...clientes[idx],
      ...(body.nombre ? { nombre: body.nombre as string } : {}),
      ...(body.email ? { email: body.email as string } : {}),
      ...(body.telefono !== undefined ? { telefono: body.telefono as string | null } : {}),
      ...(body.tipo_doc ? { tipo_doc: body.tipo_doc as string } : {}),
      ...(body.num_doc ? { num_doc: body.num_doc as string } : {}),
      updated_at: new Date().toISOString(),
    };
    return HttpResponse.json(clientes[idx]);
  }),

  // DELETE /api/v1/clientes/:id
  http.delete("*/api/v1/clientes/:id", ({ params }) => {
    const idx = clientes.findIndex((c) => c.id === params.id);
    if (idx === -1) return HttpResponse.json({ detail: "Not found" }, { status: 404 });
    clientes[idx] = { ...clientes[idx], activo: false, updated_at: new Date().toISOString() };
    return HttpResponse.json(null, { status: 204 });
  }),

  /* ── Categorias ───────────────────────────────────────────────────── */

  // GET /api/v1/productos/categorias — backend returns a bare list
  http.get("*/api/v1/productos/categorias", () => {
    return HttpResponse.json(categorias);
  }),

  // POST /api/v1/productos/categorias
  http.post("*/api/v1/productos/categorias", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const newCat: MockCategoria = {
      id: `cat-${nextCategoriaId++}`,
      nombre: body.nombre as string,
      descripcion: (body.descripcion as string) ?? null,
      activo: true,
    };
    categorias.push(newCat);
    return HttpResponse.json(newCat, { status: 201 });
  }),

  // DELETE /api/v1/productos/categorias/:id
  http.delete("*/api/v1/productos/categorias/:id", ({ params }) => {
    const idx = categorias.findIndex((c) => c.id === params.id);
    if (idx === -1) return HttpResponse.json({ detail: "Not found" }, { status: 404 });
    categorias.splice(idx, 1);
    return HttpResponse.json(null, { status: 204 });
  }),

  /* ── Productos ────────────────────────────────────────────────────── */

  // GET /api/v1/productos
  http.get("*/api/v1/productos", ({ request }) => {
    const url = new URL(request.url);
    const categoriaId = url.searchParams.get("categoria_id");
    const page = parseInt(url.searchParams.get("page") ?? "1", 10);
    const pageSize = parseInt(url.searchParams.get("page_size") ?? "20", 10);

    let filtered = productos;
    if (categoriaId) {
      filtered = filtered.filter((p) => p.categoria_id === categoriaId);
    }

    const total = filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / pageSize));
    const start = (page - 1) * pageSize;
    const items = filtered.slice(start, start + pageSize);

    return HttpResponse.json({ items, total, page, page_size: pageSize, total_pages: totalPages });
  }),

  // POST /api/v1/productos
  http.post("*/api/v1/productos", async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const catId = body.categoria_id as string;
    const cat = categorias.find((c) => c.id === catId);

    const newProducto: MockProducto = {
      id: `prod-${nextProductoId++}`,
      codigo_sku: body.codigo_sku as string,
      nombre: body.nombre as string,
      precio: body.precio as number,
      iva_porcentaje: body.iva_porcentaje as number,
      categoria_id: catId,
      categoria_nombre: cat?.nombre ?? "",
      activo: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    productos.push(newProducto);
    return HttpResponse.json(newProducto, { status: 201 });
  }),

  // PUT /api/v1/productos/:id
  http.put("*/api/v1/productos/:id", async ({ params, request }) => {
    const body = (await request.json()) as Record<string, unknown>;
    const idx = productos.findIndex((p) => p.id === params.id);
    if (idx === -1) return HttpResponse.json({ detail: "Not found" }, { status: 404 });

    const catId = (body.categoria_id as string) ?? productos[idx].categoria_id;
    const cat = categorias.find((c) => c.id === catId);

    productos[idx] = {
      ...productos[idx],
      ...(body.codigo_sku ? { codigo_sku: body.codigo_sku as string } : {}),
      ...(body.nombre ? { nombre: body.nombre as string } : {}),
      ...(body.precio !== undefined ? { precio: body.precio as number } : {}),
      ...(body.iva_porcentaje !== undefined ? { iva_porcentaje: body.iva_porcentaje as number } : {}),
      ...(body.categoria_id ? { categoria_id: catId, categoria_nombre: cat?.nombre ?? "" } : {}),
      updated_at: new Date().toISOString(),
    };
    return HttpResponse.json(productos[idx]);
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
  const { setTokens, getAccessToken } = await import(
    "../../lib/tokenStorage"
  );
  setTokens("valid-access-token", "valid-refresh-token");
  return { getAccessToken };
}

/* ── Tests ─────────────────────────────────────────────────────────── */

describe("Cliente CRUD Flow (MSW)", () => {
  it("creates cliente → list includes it → edit → deactivate", async () => {
    server.use(...crudHandlers);
    await setupAuth();

    const { createCliente, fetchClientes, updateCliente, deactivateCliente } =
      await import("../../api/clientes");

    // Create
    const created = await createCliente({
      nombre: "María García",
      email: "maria@example.com",
      telefono: "+54 11 5555-0001",
      tipo_doc: "DNI",
      num_doc: "30123456",
    });
    expect(created.nombre).toBe("María García");
    expect(created.activo).toBe(true);
    expect(created.id).toBeTruthy();

    // List — should include the new cliente
    const list1 = await fetchClientes({ page: 1, page_size: 20 });
    expect(list1.items).toHaveLength(1);
    expect(list1.items[0]!.nombre).toBe("María García");

    // Edit
    const updated = await updateCliente(created.id, {
      nombre: "María García López",
      telefono: "+54 11 5555-0002",
    });
    expect(updated.nombre).toBe("María García López");
    expect(updated.telefono).toBe("+54 11 5555-0002");

    // List reflects edit
    const list2 = await fetchClientes({ page: 1, page_size: 20 });
    expect(list2.items[0]!.nombre).toBe("María García López");

    // Deactivate (soft-delete)
    await deactivateCliente(created.id);

    // List still includes cliente (but inactive)
    const list3 = await fetchClientes({ page: 1, page_size: 20 });
    expect(list3.items).toHaveLength(1);
    expect(list3.items[0]!.activo).toBe(false);
  });

  it("search by name filters results", async () => {
    server.use(...crudHandlers);
    await setupAuth();

    const { createCliente, fetchClientes } = await import("../../api/clientes");

    await createCliente({
      nombre: "Ana López",
      email: "ana@example.com",
      tipo_doc: "DNI",
      num_doc: "11111111",
    });
    await createCliente({
      nombre: "Carlos Ruiz",
      email: "carlos@example.com",
      tipo_doc: "DNI",
      num_doc: "22222222",
    });

    const result = await fetchClientes({ search: "Ana", page: 1, page_size: 20 });
    expect(result.items).toHaveLength(1);
    expect(result.items[0]!.nombre).toBe("Ana López");
  });
});

describe("Producto CRUD Flow with Categorias (MSW)", () => {
  it("creates categoria → creates producto with categoria → list filtered", async () => {
    server.use(...crudHandlers);
    await setupAuth();

    const { createCategoria, fetchCategorias } = await import(
      "../../api/productos"
    );
    const { createProducto, fetchProductos, updateProducto } = await import(
      "../../api/productos"
    );

    // Create a categoria
    const cat = await createCategoria({ nombre: "Electrónicos" });
    expect(cat.nombre).toBe("Electrónicos");

    // Create a second categoria for filtering
    const cat2 = await createCategoria({ nombre: "Ropa" });

    // Fetch categorias list (bare array per backend contract)
    const catList = await fetchCategorias();
    expect(catList).toHaveLength(2);

    // Create a producto with the first categoria
    const prod = await createProducto({
      codigo_sku: "ELEC-001",
      nombre: "Teclado Mecánico",
      precio: 15000,
      iva_porcentaje: 21,
      categoria_id: cat.id,
    });
    expect(prod.nombre).toBe("Teclado Mecánico");
    expect(prod.categoria_nombre).toBe("Electrónicos");

    // Create another producto in the same categoria
    await createProducto({
      codigo_sku: "ELEC-002",
      nombre: "Mouse Inalámbrico",
      precio: 8000,
      iva_porcentaje: 21,
      categoria_id: cat.id,
    });

    // Create a producto in the other categoria
    await createProducto({
      codigo_sku: "ROPA-001",
      nombre: "Camiseta Algodón",
      precio: 5000,
      iva_porcentaje: 10.5,
      categoria_id: cat2.id,
    });

    // List all productos should have 3
    const all = await fetchProductos({ page: 1, page_size: 20 });
    expect(all.items).toHaveLength(3);

    // Filter by categoria_id
    const filtered = await fetchProductos({
      categoria_id: cat.id,
      page: 1,
      page_size: 20,
    });
    expect(filtered.items).toHaveLength(2);
    expect(filtered.items.every((p) => p.categoria_nombre === "Electrónicos")).toBe(true);

    // Filter by second categoria
    const filtered2 = await fetchProductos({
      categoria_id: cat2.id,
      page: 1,
      page_size: 20,
    });
    expect(filtered2.items).toHaveLength(1);
    expect(filtered2.items[0]!.nombre).toBe("Camiseta Algodón");

    // Edit producto — change categoria
    const updated = await updateProducto(prod.id, { categoria_id: cat2.id });
    expect(updated.categoria_nombre).toBe("Ropa");

    // Verify filter reflects change
    const afterEdit = await fetchProductos({
      categoria_id: cat.id,
      page: 1,
      page_size: 20,
    });
    expect(afterEdit.items).toHaveLength(1);
  });
});
