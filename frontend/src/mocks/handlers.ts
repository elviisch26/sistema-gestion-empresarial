import { http, HttpResponse } from "msw";

/* ── In-memory token store for testing ─────────────────────────────── */

let currentAccessToken = "valid-access-token";
let currentRefreshToken = "valid-refresh-token";
let refreshCount = 0;

export function resetTokens() {
  currentAccessToken = "valid-access-token";
  currentRefreshToken = "valid-refresh-token";
  refreshCount = 0;
}

export function expireAccessToken() {
  currentAccessToken = "expired-access-token";
}

export function getRefreshCount() {
  return refreshCount;
}

/* ── Handlers ──────────────────────────────────────────────────────── */

export const handlers = [
  // POST /api/v1/auth/login
  http.post("*/api/v1/auth/login", async ({ request }) => {
    const body = (await request.json()) as {
      email?: string;
      password?: string;
    };

    if (body.email === "admin@example.com" && body.password === "admin123") {
      return HttpResponse.json({
        access_token: "valid-access-token",
        refresh_token: "valid-refresh-token",
        token_type: "bearer",
      });
    }

    return HttpResponse.json(
      { detail: "Invalid email or password" },
      { status: 401 }
    );
  }),

  // POST /api/v1/auth/refresh
  http.post("*/api/v1/auth/refresh", async ({ request }) => {
    const body = (await request.json()) as {
      refresh_token?: string;
    };

    if (body.refresh_token === "valid-refresh-token") {
      refreshCount++;
      return HttpResponse.json({
        access_token: "refreshed-access-token",
        refresh_token: "refreshed-refresh-token",
        token_type: "bearer",
      });
    }

    return HttpResponse.json(
      { detail: "Invalid refresh token" },
      { status: 401 }
    );
  }),

  // GET /api/v1/auth/me
  http.get("*/api/v1/auth/me", async ({ request }) => {
    const auth = request.headers.get("Authorization");

    if (
      auth === "Bearer valid-access-token" ||
      auth === "Bearer refreshed-access-token"
    ) {
      return HttpResponse.json({
        id: "user-1",
        email: "admin@example.com",
        username: "admin",
        nombre: "Admin",
        apellido: "SGE",
        activo: true,
        roles: [
          {
            id: "role-1",
            nombre: "Administrador",
            permissions: [
              { id: "perm-1", codename: "usuarios.list", nombre: "Listar usuarios", modulo: "usuarios" },
              { id: "perm-2", codename: "roles.list", nombre: "Listar roles", modulo: "roles" },
            ],
          },
        ],
      });
    }

    return HttpResponse.json({ detail: "Unauthorized" }, { status: 401 });
  }),
];
