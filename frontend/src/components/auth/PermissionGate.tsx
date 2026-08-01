import type { ReactNode } from "react";
import { useAuth } from "../../contexts/AuthContext";

interface PermissionGateProps {
  /** The permission codename to check (e.g. "usuarios.list"). */
  permission: string;
  /** Content rendered when the user HAS the permission. */
  children: ReactNode;
  /** Optional fallback rendered when the user LACKS the permission. */
  fallback?: ReactNode;
}

/**
 * Conditionally render children based on whether the current user
 * has a specific permission assigned through their roles.
 *
 * Usage:
 * ```tsx
 * <PermissionGate permission="usuarios.create">
 *   <button>Crear Usuario</button>
 * </PermissionGate>
 * ```
 */
export default function PermissionGate({
  permission,
  children,
  fallback = null,
}: PermissionGateProps) {
  const { user } = useAuth();

  const hasPermission = user?.roles?.some((role) =>
    role.permissions?.some((p) => p.codename === permission)
  );

  if (!hasPermission) return <>{fallback}</>;
  return <>{children}</>;
}
