/* ── Locale ──────────────────────────────────────────────────────────── */

const ARS = new Intl.NumberFormat("es-AR", {
  style: "currency",
  currency: "ARS",
  minimumFractionDigits: 2,
});

const DATE = new Intl.DateTimeFormat("es-AR", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

const DATETIME = new Intl.DateTimeFormat("es-AR", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
});

/* ── Public API ─────────────────────────────────────────────────────── */

/** Format a number as Argentine Pesos (e.g. $1.234,56). */
export function currency(value: number): string {
  return ARS.format(value);
}

/** Format a Date / ISO string as dd/mm/YYYY. */
export function date(value: string | Date): string {
  const d = typeof value === "string" ? new Date(value) : value;
  return DATE.format(d);
}

/** Format a Date / ISO string as dd/mm/YYYY HH:mm. */
export function datetime(value: string | Date): string {
  const d = typeof value === "string" ? new Date(value) : value;
  return DATETIME.format(d);
}

/** Format a CUIT/CUIL number with dashes: XX-XXXXXXXX-X. */
export function documentNumber(value: string): string {
  const digits = value.replace(/\D/g, "");
  if (digits.length !== 11) return value;
  return `${digits.slice(0, 2)}-${digits.slice(2, 10)}-${digits.slice(10)}`;
}

/** Format a percentage (e.g. 21 → "21,00 %"). */
export function percentage(value: number): string {
  return `${value.toFixed(2).replace(".", ",")} %`;
}
