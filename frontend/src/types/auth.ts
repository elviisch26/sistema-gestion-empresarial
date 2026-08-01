/** Mirrors the backend LoginRequest schema. */
export interface LoginRequest {
  email: string;
  password: string;
}

/** Mirrors the backend TokenResponse schema. */
export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

/** Mirrors the backend RefreshRequest schema. */
export interface RefreshRequest {
  refresh_token: string;
}

/** Mirrors the backend PasswordChange schema. */
export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
}

/** Decoded JWT payload (access token). */
export interface JwtPayload {
  sub: string;
  iat: number;
  exp: number;
  type: "access" | "refresh";
}

/** Simplified permission returned from the user detail endpoint. */
export interface Permission {
  id: string;
  codename: string;
  nombre: string;
  modulo: string;
}

/** User info returned by get_current_user dependency. */
export interface User {
  id: string;
  email: string;
  username: string;
  nombre: string;
  apellido: string;
  activo: boolean;
  roles: Array<{
    id: string;
    nombre: string;
    permissions: Permission[];
  }>;
}

/** Auth context state shape. */
export interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
}
