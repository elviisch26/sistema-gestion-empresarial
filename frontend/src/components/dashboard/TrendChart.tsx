import { useState } from "react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import type { TrendPoint, Agrupacion } from "../../types/dashboard";
import { currency } from "../../lib/format";
import { cn } from "../../lib/utils";

interface TrendChartProps {
  data: TrendPoint[];
  isLoading?: boolean;
  chartType?: "line" | "bar";
}

const agrupaciones: { value: Agrupacion; label: string }[] = [
  { value: "daily", label: "Diario" },
  { value: "weekly", label: "Semanal" },
  { value: "monthly", label: "Mensual" },
];

const formatAxis = (value: number): string =>
  new Intl.NumberFormat("es-AR", {
    style: "currency",
    currency: "ARS",
    notation: "compact",
    maximumFractionDigits: 1,
  }).format(value);

export default function TrendChart({
  data,
  isLoading = false,
  chartType = "line",
}: TrendChartProps) {
  const [agrupacion, setAgrupacion] = useState<Agrupacion>("daily");
  const [chartStyle, setChartStyle] = useState<"line" | "bar">(chartType);
  const [compact, setCompact] = useState(false);

  if (isLoading) {
    return (
      <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-card">
        <div className="mb-4 h-5 w-40 rounded bg-gray-200 animate-pulse" />
        <div className="h-64 rounded bg-gray-100 animate-pulse" />
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-card">
      {/* Header */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-base font-semibold text-gray-900">
          {compact ? "" : "Tendencia de Ventas"}
        </h3>
        <div className="flex gap-1 rounded-lg bg-gray-100 p-0.5">
          {agrupaciones.map((a) => (
            <button
              key={a.value}
              type="button"
              onClick={() => setAgrupacion(a.value)}
              className={cn(
                "rounded-md px-3 py-1 text-xs font-medium transition-colors",
                agrupacion === a.value
                  ? "bg-white text-gray-900 shadow-sm"
                  : "text-gray-500 hover:text-gray-700"
              )}
            >
              {a.label}
            </button>
          ))}
        </div>
      </div>

      {/* Chart */}
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          {chartStyle === "line" ? (
            <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis
                dataKey="periodo"
                tick={{ fontSize: 11, fill: "#6b7280" }}
                tickLine={false}
                axisLine={{ stroke: "#e5e7eb" }}
              />
              <YAxis
                tick={{ fontSize: 11, fill: "#6b7280" }}
                tickLine={false}
                axisLine={false}
                width={90}
                tickFormatter={(value: number) => formatAxis(value)}
              />
              <Tooltip
                formatter={(value) => currency(Number(value))}
                contentStyle={{
                  borderRadius: "8px",
                  border: "1px solid #e5e7eb",
                  boxShadow: "0 4px 6px -1px rgba(0,0,0,0.08)",
                }}
              />
              <Line
                type="monotone"
                dataKey="total"
                stroke="#0d6e6e"
                strokeWidth={2}
                dot={{ r: 3, fill: "#0d6e6e" }}
                activeDot={{ r: 5 }}
              />
            </LineChart>
          ) : (
            <BarChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis
                dataKey="periodo"
                tick={{ fontSize: 11, fill: "#6b7280" }}
                tickLine={false}
                axisLine={{ stroke: "#e5e7eb" }}
              />
              <YAxis
                tick={{ fontSize: 11, fill: "#6b7280" }}
                tickLine={false}
                axisLine={false}
                width={90}
                tickFormatter={(value: number) => formatAxis(value)}
              />
              <Tooltip
                formatter={(value) => currency(Number(value))}
                contentStyle={{
                  borderRadius: "8px",
                  border: "1px solid #e5e7eb",
                  boxShadow: "0 4px 6px -1px rgba(0,0,0,0.08)",
                }}
              />
              <Bar dataKey="total" fill="#0d6e6e" radius={[4, 4, 0, 0]} />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
