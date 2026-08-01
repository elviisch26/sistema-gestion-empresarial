import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useEffect, useMemo } from "react";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import type { ProductoResponse, Categoria } from "../../types/productos";
import { currency } from "../../lib/format";

/* ── Schema ────────────────────────────────────────────────────────── */

const ivaOptions = [
  { value: "5", label: "5 %" },
  { value: "10.5", label: "10,5 %" },
  { value: "21", label: "21 %" },
];

export const productoSchema = z.object({
  codigo_sku: z
    .string()
    .min(1, "El código SKU es requerido")
    .max(50, "Máximo 50 caracteres"),
  nombre: z
    .string()
    .min(1, "El nombre es requerido")
    .max(200, "Máximo 200 caracteres"),
  precio: z.coerce
    .number({ invalid_type_error: "El precio debe ser un número" })
    .positive("El precio debe ser mayor a 0"),
  iva_porcentaje: z.coerce.number().min(0).max(100),
  categoria_id: z.string().min(1, "Seleccione una categoría"),
});

export type ProductoFormData = z.infer<typeof productoSchema>;

/* ── Props ─────────────────────────────────────────────────────────── */

interface ProductoFormProps {
  producto?: ProductoResponse | null;
  categorias: Categoria[];
  onSubmit: (data: ProductoFormData) => Promise<void>;
  onCancel: () => void;
  isSubmitting?: boolean;
}

/* ── Form ──────────────────────────────────────────────────────────── */

export default function ProductoForm({
  producto,
  categorias,
  onSubmit,
  onCancel,
  isSubmitting = false,
}: ProductoFormProps) {
  const isEditing = !!producto;

  const {
    register,
    handleSubmit,
    watch,
    reset,
    formState: { errors },
  } = useForm<ProductoFormData>({
    resolver: zodResolver(productoSchema),
    defaultValues: {
      codigo_sku: "",
      nombre: "",
      precio: 0,
      iva_porcentaje: 21,
      categoria_id: "",
    },
  });

  /* Populate form when editing */
  useEffect(() => {
    if (producto) {
      reset({
        codigo_sku: producto.codigo_sku,
        nombre: producto.nombre,
        precio: producto.precio,
        iva_porcentaje: producto.iva_porcentaje,
        categoria_id: producto.categoria_id,
      });
    }
  }, [producto, reset]);

  /* Live IVA preview */
  const precio = watch("precio");
  const ivaPct = watch("iva_porcentaje");

  const ivaPreview = useMemo(() => {
    const p = Number(precio) || 0;
    const i = Number(ivaPct) || 0;
    const iva = p * (i / 100);
    return {
      iva,
      total: p + iva,
    };
  }, [precio, ivaPct]);

  const categoriaOptions = categorias
    .filter((c) => c.activo)
    .map((c) => ({ value: c.id, label: c.nombre }));

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
      <Input
        label="Código SKU"
        placeholder="PROD-001"
        error={errors.codigo_sku?.message}
        {...register("codigo_sku")}
      />

      <Input
        label="Nombre"
        placeholder="Nombre del producto"
        error={errors.nombre?.message}
        {...register("nombre")}
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Input
          label="Precio (sin IVA)"
          type="number"
          step="0.01"
          min="0"
          placeholder="100.00"
          error={errors.precio?.message}
          {...register("precio")}
        />
        <Select
          label="IVA"
          options={ivaOptions}
          error={errors.iva_porcentaje?.message}
          {...register("iva_porcentaje", { valueAsNumber: true })}
        />
      </div>

      <Select
        label="Categoría"
        options={categoriaOptions}
        placeholder="Seleccione una categoría"
        error={errors.categoria_id?.message}
        {...register("categoria_id")}
      />

      {/* IVA Preview */}
      <div className="rounded-lg bg-gray-50 p-4 text-sm">
        <h4 className="mb-2 font-medium text-gray-700">Vista previa IVA</h4>
        <div className="space-y-1 text-gray-600">
          <div className="flex justify-between">
            <span>Precio sin IVA:</span>
            <span>{currency(ivaPreview.total - ivaPreview.iva)}</span>
          </div>
          <div className="flex justify-between">
            <span>IVA ({Number(ivaPct) || 0} %):</span>
            <span>{currency(ivaPreview.iva)}</span>
          </div>
          <div className="flex justify-between border-t border-gray-200 pt-1 font-semibold text-gray-900">
            <span>Precio con IVA:</span>
            <span>{currency(ivaPreview.total)}</span>
          </div>
        </div>
      </div>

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
          {isEditing ? "Guardar cambios" : "Crear producto"}
        </Button>
      </div>
    </form>
  );
}
