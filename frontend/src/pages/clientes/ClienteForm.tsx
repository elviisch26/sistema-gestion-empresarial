import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useEffect } from "react";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import type { ClienteResponse } from "../../types/clientes";

/* ── Schema ────────────────────────────────────────────────────────── */

const tipoDocOptions = [
  { value: "DNI", label: "DNI" },
  { value: "CUIL", label: "CUIL" },
  { value: "CUIT", label: "CUIT" },
];

export const clienteSchema = z.object({
  nombre: z
    .string()
    .min(1, "El nombre es requerido")
    .max(120, "Máximo 120 caracteres"),
  // Email is optional in the backend (ClienteCreate.email: str | None = None).
  // Accept null too: the edit path pre-fills `cliente.email` which is null
  // for clients without email.
  email: z
    .string()
    .email("Ingrese un email válido")
    .or(z.literal(""))
    .nullable()
    .optional()
    .transform((v) => (v ? v : null)),
  telefono: z
    .string()
    .nullable()
    .optional()
    .transform((v) => v || null),
  tipo_doc: z.enum(["DNI", "CUIL", "CUIT"], {
    required_error: "Seleccione un tipo de documento",
  }),
  num_doc: z
    .string()
    .min(1, "El número de documento es requerido")
    .max(20, "Máximo 20 caracteres"),
});

export type ClienteFormData = z.infer<typeof clienteSchema>;

/* ── Props ─────────────────────────────────────────────────────────── */

interface ClienteFormProps {
  cliente?: ClienteResponse | null;
  onSubmit: (data: ClienteFormData) => Promise<void>;
  onCancel: () => void;
  isSubmitting?: boolean;
}

/* ── Form ──────────────────────────────────────────────────────────── */

export default function ClienteForm({
  cliente,
  onSubmit,
  onCancel,
  isSubmitting = false,
}: ClienteFormProps) {
  const isEditing = !!cliente;

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<ClienteFormData>({
    resolver: zodResolver(clienteSchema),
    defaultValues: {
      nombre: "",
      email: "",
      telefono: "",
      tipo_doc: "DNI",
      num_doc: "",
    },
  });

  /* Populate form when editing */
  useEffect(() => {
    if (cliente) {
      reset({
        nombre: cliente.nombre,
        email: cliente.email,
        telefono: cliente.telefono ?? "",
        tipo_doc: cliente.tipo_doc as "DNI" | "CUIL" | "CUIT",
        num_doc: cliente.num_doc,
      });
    }
  }, [cliente, reset]);

  return (
    <form onSubmit={handleSubmit(onSubmit)} noValidate className="space-y-4">
      <Input
        label="Nombre"
        placeholder="Juan Pérez"
        error={errors.nombre?.message}
        {...register("nombre")}
      />

      <Input
        label="Email (opcional)"
        type="email"
        placeholder="cliente@ejemplo.com"
        error={errors.email?.message}
        {...register("email")}
      />

      <Input
        label="Teléfono"
        placeholder="+54 11 1234-5678"
        error={errors.telefono?.message}
        {...register("telefono")}
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Select
          label="Tipo Documento"
          options={tipoDocOptions}
          error={errors.tipo_doc?.message}
          {...register("tipo_doc")}
        />
        <Input
          label="N° Documento"
          placeholder={isEditing ? "20-12345678-9" : "12345678"}
          error={errors.num_doc?.message}
          {...register("num_doc")}
        />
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
          {isEditing ? "Guardar cambios" : "Crear cliente"}
        </Button>
      </div>
    </form>
  );
}
