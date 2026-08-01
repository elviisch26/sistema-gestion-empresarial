import { useState, useCallback } from "react";
import Button from "../components/ui/Button";
import Select from "../components/ui/Select";
import DateRangePicker from "../components/ui/DateRangePicker";
import { useFileDownload } from "../hooks/useFileDownload";

type TipoReporte = "ventas" | "inventario" | "clientes";
type FormatoReporte = "csv" | "xlsx" | "json";

const tiposReporte: { value: TipoReporte; label: string }[] = [
  { value: "ventas", label: "Ventas" },
  { value: "inventario", label: "Inventario" },
  { value: "clientes", label: "Clientes" },
];

const formatos: { value: FormatoReporte; label: string }[] = [
  { value: "csv", label: "CSV" },
  { value: "xlsx", label: "Excel (XLSX)" },
  { value: "json", label: "JSON" },
];

/** Map report type to the API endpoint path segment. */
const endpointMap: Record<TipoReporte, string> = {
  ventas: "/reportes/ventas",
  inventario: "/reportes/inventario",
  clientes: "/reportes/clientes",
};

/** Map report type to default filename. */
const filenameMap: Record<TipoReporte, string> = {
  ventas: "reporte-ventas",
  inventario: "reporte-inventario",
  clientes: "reporte-clientes",
};

export default function ReportesPage() {
  const [tipo, setTipo] = useState<TipoReporte>("ventas");
  const [formato, setFormato] = useState<FormatoReporte>("csv");
  const [fechaDesde, setFechaDesde] = useState("");
  const [fechaHasta, setFechaHasta] = useState("");
  const { download, isDownloading, error } = useFileDownload();

  const handleDownload = useCallback(async () => {
    const baseUrl = endpointMap[tipo];
    const params = new URLSearchParams();
    params.set("formato", formato);
    if (fechaDesde) params.set("fecha_desde", fechaDesde);
    if (fechaHasta) params.set("fecha_hasta", fechaHasta);

    const url = `${baseUrl}?${params.toString()}`;
    const ext = formato === "xlsx" ? "xlsx" : formato === "csv" ? "csv" : "json";
    const filename = `${filenameMap[tipo]}-${new Date().toISOString().slice(0, 10)}.${ext}`;

    await download(url, filename);
  }, [tipo, formato, fechaDesde, fechaHasta, download]);

  return (
    <div>
      {/* Page title */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Reportes</h1>
        <p className="mt-1 text-sm text-gray-500">
          Descargar reportes en formato CSV, Excel o JSON.
        </p>
      </div>

      {/* Form card */}
      <div className="max-w-xl rounded-xl border border-gray-200 bg-white p-6 shadow-card">
        <div className="space-y-5">
          {/* Tipo de reporte */}
          <Select
            label="Tipo de reporte"
            options={tiposReporte}
            value={tipo}
            onChange={(e) => setTipo(e.target.value as TipoReporte)}
          />

          {/* Formato */}
          <Select
            label="Formato"
            options={formatos}
            value={formato}
            onChange={(e) => setFormato(e.target.value as FormatoReporte)}
          />

          {/* Date range */}
          <DateRangePicker
            fechaDesde={fechaDesde}
            fechaHasta={fechaHasta}
            onFechaDesdeChange={setFechaDesde}
            onFechaHastaChange={setFechaHasta}
          />

          {/* Error */}
          {error && (
            <div className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {/* Download button */}
          <Button
            onClick={handleDownload}
            loading={isDownloading}
            className="w-full sm:w-auto"
          >
            {isDownloading ? "Descargando..." : "Descargar reporte"}
          </Button>
        </div>
      </div>
    </div>
  );
}
