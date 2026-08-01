import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";

/* ── Schema ────────────────────────────────────────────────────────── */

const tipoOptions = [
  { value: "entrada", label: "Entrada" },
  { value: "salida", label: "Salida" },
];

export const ajusteSchema = z.object({
  producto_id: z.string().min(1, "Seleccione un producto"),
  // Tipo is UI-only: the backend contract has no `tipo` field, the sign of
  // `cantidad` drives the direction (positive = entrada, negative = salida).
  tipo: z.enum(["entrada", "salida"], {
    required_error: "Seleccione un tipo",
  }),
  cantidad: z.coerce
    .number({ invalid_type_error: "La cantidad debe ser un número" })
    .int("Debe ser un número entero")
    .positive("Debe ser mayor a 0"),
  // Motivo is optional in the backend (AjusteRequest.motivo: str | None = None).
  motivo: z
    .string()
    .max(255, "Máximo 255 caracteres")
    .optional()
    .transform((v) => (v ? v : null)),
});

export type AjusteFormData = z.infer<typeof ajusteSchema>;

/* ── Props ─────────────────────────────────────────────────────────── */

interface AjusteFormProps {
  productoOptions: Array<{ value: string; label: string }>;
  onSubmit: (data: AjusteFormData) => Promise<void>;
  onCancel: () => void;
  isSubmitting?: boolean;
}

/* ── Form ──────────────────────────────────────────────────────────── */

export default function AjusteForm({
  productoOptions,
  onSubmit,
  onCancel,
  isSubmitting = false,
}: AjusteFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<AjusteFormData>({
    resolver: zodResolver(ajusteSchema),
    defaultValues: {
      producto_id: "",
      tipo: "entrada",
      cantidad: 1,
      motivo: "",
    },
  });

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
      <Select
        label="Producto"
        options={productoOptions}
        placeholder="Seleccione un producto"
        error={errors.producto_id?.message}
        {...register("producto_id")}
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Select
          label="Tipo"
          options={tipoOptions}
          error={errors.tipo?.message}
          {...register("tipo")}
        />
        <Input
          label="Cantidad"
          type="number"
          min="1"
          step="1"
          placeholder="1"
          error={errors.cantidad?.message}
          {...register("cantidad")}
        />
      </div>

      <Input
        label="Motivo (opcional)"
        placeholder="Ej: Recepción proveedor #123"
        error={errors.motivo?.message}
        {...register("motivo")}
      />

      <div className="flex items-center justify-end gap-3 pt-2">
        <Button
          type="button"
          variant="ghost"
          onClick={onCancel}
          disabled={isSubmitting}
        >
          Cancelar
        </Button>
        <Button type="submit" loading={isSubmitting}>
          Registrar ajuste
        </Button>
      </div>
    </form>
  );
}
