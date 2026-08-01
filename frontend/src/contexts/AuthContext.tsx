import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { loginApi } from "../api/auth";
import type { LoginRequest, User } from "../types/auth";
import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  isRefreshTokenExpired,
  setTokens,
} from "../lib/tokenStorage";

/* ── Context shape ────────────────────────────────────────────────── */

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

/* ── Provider ──────────────────────────────────────────────────────── */

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  /** Attempt to hydrate user state from an existing token on mount. */
  useEffect(() => {
    const token = getAccessToken();
    if (token && !isRefreshTokenExpired()) {
      // We have a stored token. Try to fetch the user profile.
      // If /auth/me is unavailable, the API falls back to a minimal
      // payload derived from JWT claims (see fetchCurrentUserApi).
      import("../api/auth")
        .then(({ fetchCurrentUserApi }) => fetchCurrentUserApi())
        .then(setUser)
        .catch(() => {
          // If anything goes wrong, clear and redirect.
          clearTokens();
          setUser(null);
        })
        .finally(() => setIsLoading(false));
    } else {
      if (isRefreshTokenExpired()) {
        clearTokens();
      }
      setIsLoading(false);
    }
  }, []);

  const login = useCallback(async (credentials: LoginRequest) => {
    const tokens = await loginApi(credentials);
    setTokens(tokens.access_token, tokens.refresh_token);

    // Fetch user profile after successful login.
    const { fetchCurrentUserApi } = await import("../api/auth");
    try {
      const userData = await fetchCurrentUserApi();
      setUser(userData);
    } catch {
      // Fallback: minimal user from token.
      setUser({
        id: "",
        email: credentials.email,
        username: "",
        nombre: "Usuario",
        apellido: "",
        activo: true,
        roles: [],
      });
    }
  }, []);

  const logout = useCallback(() => {
    clearTokens();
    setUser(null);
  }, []);

  const refreshUser = useCallback(async () => {
    try {
      const { fetchCurrentUserApi } = await import("../api/auth");
      const userData = await fetchCurrentUserApi();
      setUser(userData);
    } catch {
      // If the refresh fails, just keep the current user state.
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isAuthenticated: user !== null,
      isLoading,
      login,
      logout,
      refreshUser,
    }),
    [user, isLoading, login, logout, refreshUser]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

/* ── Hook ──────────────────────────────────────────────────────────── */

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
