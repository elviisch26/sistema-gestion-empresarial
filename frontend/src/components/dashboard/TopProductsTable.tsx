import type { TopProduct } from "../../types/dashboard";
import { currency } from "../../lib/format";
import { cn } from "../../lib/utils";

interface TopProductsTableProps {
  data: TopProduct[];
  isLoading?: boolean;
}

export default function TopProductsTable({ data, isLoading }: TopProductsTableProps) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white shadow-card">
      <div className="border-b border-gray-200 px-5 py-4">
        <h3 className="text-base font-semibold text-gray-900">
          Productos más vendidos
        </h3>
      </div>

      {isLoading ? (
        <div className="space-y-3 p-5 animate-pulse">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="flex items-center gap-4">
              <div className="h-8 w-8 rounded-full bg-gray-200" />
              <div className="flex-1 space-y-1">
                <div className="h-4 w-40 rounded bg-gray-200" />
                <div className="h-3 w-24 rounded bg-gray-200" />
              </div>
              <div className="h-4 w-20 rounded bg-gray-200" />
            </div>
          ))}
        </div>
      ) : data.length === 0 ? (
        <div className="flex items-center justify-center py-12 text-sm text-gray-500">
          No hay datos de productos.
        </div>
      ) : (
        <div className="divide-y divide-gray-100">
          {data.map((product, index) => (
            <div
              key={product.producto_id}
              className="flex items-center gap-4 px-5 py-3 transition-colors hover:bg-gray-50"
            >
              {/* Position badge */}
              <span
                className={cn(
                  "flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-bold",
                  index === 0
                    ? "bg-yellow-100 text-yellow-700"
                    : index === 1
                      ? "bg-gray-100 text-gray-600"
                      : index === 2
                        ? "bg-orange-100 text-orange-700"
                        : "bg-gray-50 text-gray-400"
                )}
              >
                {index + 1}
              </span>

              {/* Product info */}
              <div className="min-w-0 flex-1">
                <p className="truncate text-sm font-medium text-gray-900">
                  {product.producto_nombre}
                </p>
                <p className="text-xs text-gray-500">
                  {product.total_vendido} unidades
                </p>
              </div>

              {/* Revenue */}
              <p className="text-sm font-semibold text-gray-900">
                {currency(product.ingresos_totales)}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
