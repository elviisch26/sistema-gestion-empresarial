import {
  describe,
  it,
  expect,
  beforeAll,
  afterAll,
  afterEach,
  vi,
} from "vitest";
import { server } from "../server";
import { resetTokens, expireAccessToken, getRefreshCount } from "../handlers";

/* ── Mock jwtDecode for test tokens ────────────────────────────────── */

vi.mock("jwt-decode", () => ({
  jwtDecode: vi.fn((token: string) => {
    if (token === "valid-refresh-token" || token === "refreshed-refresh-token") {
      return {
        sub: "user-1",
        iat: Math.floor(Date.now() / 1000) - 100,
        exp: Math.floor(Date.now() / 1000) + 3600,
        type: "refresh",
      };
    }
    if (token === "expired-access-token") {
      return {
        sub: "user-1",
        iat: Math.floor(Date.now() / 1000) - 7200,
        exp: Math.floor(Date.now() / 1000) - 3600,
        type: "access",
      };
    }
    // Default: valid
    return {
      sub: "user-1",
      iat: Math.floor(Date.now() / 1000) - 100,
      exp: Math.floor(Date.now() / 1000) + 3600,
      type: "access",
    };
  }),
}));

/* ── Setup MSW ─────────────────────────────────────────────────────── */

beforeAll(() => server.listen({ onUnhandledRequest: "bypass" }));
afterEach(() => {
  server.resetHandlers();
  resetTokens();
  localStorage.clear();
  vi.restoreAllMocks();
});
afterAll(() => server.close());

/* ── Helpers ───────────────────────────────────────────────────────── */

async function importModules() {
  const { setTokens, getAccessToken, clearTokens } = await import(
    "../../lib/tokenStorage"
  );
  const api = (await import("../../lib/axios")).default;
  return { setTokens, getAccessToken, clearTokens, api };
}

describe("Auth Flow Integration (MSW)", () => {
  it("H1: login → tokens stored → user fetch succeeds", async () => {
    const { setTokens, getAccessToken } = await importModules();
    const { loginApi, fetchCurrentUserApi } = await import("../../api/auth");

    const tokens = await loginApi({
      email: "admin@example.com",
      password: "admin123",
    });
    expect(tokens.access_token).toBe("valid-access-token");
    expect(tokens.refresh_token).toBe("valid-refresh-token");

    setTokens(tokens.access_token, tokens.refresh_token);
    expect(getAccessToken()).toBe("valid-access-token");

    const user = await fetchCurrentUserApi();
    expect(user.email).toBe("admin@example.com");
    expect(user.nombre).toBe("Admin");
    expect(user.roles).toHaveLength(1);
    expect(user.roles[0]!.permissions).toHaveLength(2);
  });

  it("E1: 401 → token refresh → original request replayed", async () => {
    const { setTokens } = await importModules();
    const api = (await import("../../lib/axios")).default;

    setTokens("expired-access-token", "valid-refresh-token");

    const response = await api.get("/auth/me");
    expect(response.status).toBe(200);
    expect(response.data.email).toBe("admin@example.com");
    expect(getRefreshCount()).toBeGreaterThanOrEqual(1);
  });

  it("E2: login with wrong password → 401 error → no token stored", async () => {
    const { clearTokens, getAccessToken } = await importModules();
    clearTokens();
    const { loginApi } = await import("../../api/auth");

    await expect(
      loginApi({ email: "admin@example.com", password: "wrong" })
    ).rejects.toThrow();

    expect(getAccessToken()).toBeNull();
  });

  it("parallel 401s trigger a single refresh call", async () => {
    const { setTokens } = await importModules();
    const api = (await import("../../lib/axios")).default;

    setTokens("expired-access-token", "valid-refresh-token");

    const results = await Promise.allSettled([
      api.get("/auth/me"),
      api.get("/auth/me"),
      api.get("/auth/me"),
    ]);

    const fulfilled = results.filter((r) => r.status === "fulfilled");
    expect(fulfilled).toHaveLength(3);
    expect(getRefreshCount()).toBe(1);
  });
});
