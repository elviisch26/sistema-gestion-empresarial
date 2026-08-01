import { cn } from "../../lib/utils";

interface DateRangePickerProps {
  fechaDesde: string;
  fechaHasta: string;
  onFechaDesdeChange: (value: string) => void;
  onFechaHastaChange: (value: string) => void;
  className?: string;
}

export default function DateRangePicker({
  fechaDesde,
  fechaHasta,
  onFechaDesdeChange,
  onFechaHastaChange,
  className,
}: DateRangePickerProps) {
  return (
    <div className={cn("flex flex-wrap items-end gap-3", className)}>
      <div>
        <label
          htmlFor="date-from"
          className="mb-1 block text-xs font-medium text-gray-600"
        >
          Desde
        </label>
        <input
          id="date-from"
          type="date"
          value={fechaDesde}
          onChange={(e) => onFechaDesdeChange(e.target.value)}
          className="block rounded-lg border border-gray-300 px-3 py-2 text-sm text-gray-900 transition-colors focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 focus:outline-none"
        />
      </div>
      <div>
        <label
          htmlFor="date-to"
          className="mb-1 block text-xs font-medium text-gray-600"
        >
          Hasta
        </label>
        <input
          id="date-to"
          type="date"
          value={fechaHasta}
          onChange={(e) => onFechaHastaChange(e.target.value)}
          className="block rounded-lg border border-gray-300 px-3 py-2 text-sm text-gray-900 transition-colors focus:border-primary-500 focus:ring-2 focus:ring-primary-500/20 focus:outline-none"
        />
      </div>
    </div>
  );
}
