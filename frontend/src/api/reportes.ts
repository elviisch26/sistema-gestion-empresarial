import api from "../lib/axios";

type Formato = "csv" | "xlsx" | "json";

/**
 * Download a ventas report as a blob.
 * GET /api/v1/reportes/ventas?formato=
 */
export async function descargarReporteVentas(
  formato: Formato,
  params?: { fecha_desde?: string; fecha_hasta?: string }
): Promise<Blob> {
  const { data } = await api.get<Blob>("/reportes/ventas", {
    params: { ...params, formato },
    responseType: "blob",
  });
  return data;
}

/**
 * Download an inventario report as a blob.
 * GET /api/v1/reportes/inventario?formato=
 */
export async function descargarReporteInventario(
  formato: Formato,
  params?: { fecha_desde?: string; fecha_hasta?: string }
): Promise<Blob> {
  const { data } = await api.get<Blob>("/reportes/inventario", {
    params: { ...params, formato },
    responseType: "blob",
  });
  return data;
}

/**
 * Download a clientes report as a blob.
 * GET /api/v1/reportes/clientes?formato=
 */
export async function descargarReporteClientes(
  formato: Formato,
  params?: { fecha_desde?: string; fecha_hasta?: string }
): Promise<Blob> {
  const { data } = await api.get<Blob>("/reportes/clientes", {
    params: { ...params, formato },
    responseType: "blob",
  });
  return data;
}
