import { jwtDecode } from "jwt-decode";
import type { JwtPayload } from "../types/auth";

const ACCESS_KEY = "sge_access_token";
const REFRESH_KEY = "sge_refresh_token";

/** Persist the token pair to localStorage. */
export function setTokens(access: string, refresh: string): void {
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

/** Retrieve the stored access token, or null. */
export function getAccessToken(): string | null {
  return localStorage.getItem(ACCESS_KEY);
}

/** Retrieve the stored refresh token, or null. */
export function getRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_KEY);
}

/** Remove all tokens from storage (logout). */
export function clearTokens(): void {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

/** Check whether the stored access token is expired (or missing). */
export function isAccessTokenExpired(): boolean {
  const token = getAccessToken();
  if (!token) return true;

  try {
    const { exp } = jwtDecode<JwtPayload>(token);
    return Date.now() >= exp * 1000;
  } catch {
    return true;
  }
}

/** Check whether the stored refresh token is expired. */
export function isRefreshTokenExpired(): boolean {
  const token = getRefreshToken();
  if (!token) return true;

  try {
    const { exp } = jwtDecode<JwtPayload>(token);
    return Date.now() >= exp * 1000;
  } catch {
    return true;
  }
}

/** Return truthy if we have a (potentially expired) access token. */
export function hasToken(): boolean {
  return getAccessToken() !== null;
}
