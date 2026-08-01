import { jwtDecode } from "jwt-decode";
import api from "../lib/axios";
import { getAccessToken } from "../lib/tokenStorage";
import type {
  LoginRequest,
  PasswordChangeRequest,
  TokenResponse,
  User,
} from "../types/auth";

/**
 * Submit credentials to the backend and receive a JWT token pair.
 * POST /api/v1/auth/login
 */
export async function loginApi(
  credentials: LoginRequest
): Promise<TokenResponse> {
  const { data } = await api.post<TokenResponse>("/auth/login", credentials);
  return data;
}

/**
 * Exchange a valid refresh token for a new token pair.
 * POST /api/v1/auth/refresh
 */
export async function refreshApi(
  refreshToken: string
): Promise<TokenResponse> {
  const { data } = await api.post<TokenResponse>("/auth/refresh", {
    refresh_token: refreshToken,
  });
  return data;
}

/**
 * Change the current user's password.
 * POST /api/v1/auth/change-password
 */
export async function changePasswordApi(
  payload: PasswordChangeRequest
): Promise<void> {
  await api.post("/auth/change-password", payload);
}

/**
 * Fetch the current user's profile from /auth/me.
 * If the endpoint doesn't exist yet, fall back to building a
 * minimal profile from the JWT access token.
 */
export async function fetchCurrentUserApi(): Promise<User> {
  try {
    const { data } = await api.get<User>("/auth/me");
    return data;
  } catch {
    const token = getAccessToken();
    if (!token) throw new Error("No access token");

    const payload = jwtDecode<{ sub: string }>(token);
    return {
      id: payload.sub,
      email: "",
      username: "",
      nombre: "Usuario",
      apellido: "",
      activo: true,
      roles: [],
    } satisfies User;
  }
}
