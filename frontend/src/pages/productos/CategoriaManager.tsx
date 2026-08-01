import { useState } from "react";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Badge from "../../components/ui/Badge";
import {
  useCategoriasList,
  useCreateCategoria,
  useUpdateCategoria,
  useDeleteCategoria,
} from "../../hooks/useProductos";
import type { Categoria } from "../../types/productos";

export default function CategoriaManager() {
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState<Categoria | null>(null);
  const [nombre, setNombre] = useState("");
  const [descripcion, setDescripcion] = useState("");

  const { data, isLoading } = useCategoriasList();
  const createMutation = useCreateCategoria();
  const updateMutation = useUpdateCategoria();
  const deleteMutation = useDeleteCategoria();

  const categorias = data ?? [];

  const resetForm = () => {
    setNombre("");
    setDescripcion("");
    setEditing(null);
  };

  const openCreate = () => {
    resetForm();
    setOpen(true);
  };

  const openEdit = (cat: Categoria) => {
    setEditing(cat);
    setNombre(cat.nombre);
    setDescripcion(cat.descripcion ?? "");
    setOpen(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!nombre.trim()) return;

    if (editing) {
      await updateMutation.mutateAsync({
        id: editing.id,
        data: { nombre: nombre.trim(), descripcion: descripcion.trim() || null },
      });
    } else {
      await createMutation.mutateAsync({
        nombre: nombre.trim(),
        descripcion: descripcion.trim() || null,
      });
    }
    resetForm();
    setOpen(false);
  };

  const handleDelete = async (id: string) => {
    if (window.confirm("¿Eliminar esta categoría?")) {
      await deleteMutation.mutateAsync(id);
    }
  };

  return (
    <>
      <Button variant="secondary" size="sm" onClick={openCreate}>
        + Categoría
      </Button>

      <Modal
        open={open}
        onClose={() => { setOpen(false); resetForm(); }}
        title={editing ? "Editar categoría" : "Nueva categoría"}
        size="sm"
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            label="Nombre"
            placeholder="Electrónicos"
            value={nombre}
            onChange={(e) => setNombre(e.target.value)}
          />
          <Input
            label="Descripción"
            placeholder="Productos electrónicos"
            value={descripcion}
            onChange={(e) => setDescripcion(e.target.value)}
          />
          <div className="flex justify-end gap-3">
            <Button
              type="button"
              variant="ghost"
              onClick={() => { setOpen(false); resetForm(); }}
            >
              Cancelar
            </Button>
            <Button type="submit" loading={createMutation.isPending || updateMutation.isPending}>
              {editing ? "Guardar" : "Crear"}
            </Button>
          </div>
        </form>
      </Modal>

      {/* Inline list */}
      {isLoading ? (
        <div className="mt-2 text-sm text-gray-500">Cargando...</div>
      ) : (
        <div className="mt-2 space-y-1">
          {categorias.length === 0 && (
            <p className="text-sm text-gray-400">Sin categorías.</p>
          )}
          {categorias.map((cat) => (
            <div
              key={cat.id}
              className="flex items-center justify-between rounded-md px-3 py-2 hover:bg-gray-50"
            >
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-gray-700">
                  {cat.nombre}
                </span>
                {!cat.activo && <Badge variant="danger">Inactiva</Badge>}
              </div>
              <div className="flex gap-1">
                <button
                  type="button"
                  onClick={() => openEdit(cat)}
                  className="inline-flex items-center gap-1 py-1 px-1.5 -m-1 text-xs text-primary-500 hover:text-primary-700"
                >
                  Editar
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(cat.id)}
                  className="inline-flex items-center gap-1 py-1 px-1.5 -m-1 text-xs text-danger hover:text-red-700"
                >
                  Eliminar
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
