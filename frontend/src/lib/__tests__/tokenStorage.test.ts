import { describe, it, expect, beforeEach, vi } from "vitest";
import {
  setTokens,
  getAccessToken,
  getRefreshToken,
  clearTokens,
  isAccessTokenExpired,
  hasToken,
} from "../tokenStorage";

// Mock jwt-decode
vi.mock("jwt-decode", () => ({
  jwtDecode: vi.fn(),
}));

import { jwtDecode } from "jwt-decode";
const mockJwtDecode = jwtDecode as ReturnType<typeof vi.fn>;

describe("tokenStorage", () => {
  beforeEach(() => {
    localStorage.clear();
    mockJwtDecode.mockReset();
  });

  describe("setTokens / getAccessToken / getRefreshToken", () => {
    it("stores and retrieves access and refresh tokens", () => {
      setTokens("access-123", "refresh-456");
      expect(getAccessToken()).toBe("access-123");
      expect(getRefreshToken()).toBe("refresh-456");
    });

    it("overwrites previously stored tokens", () => {
      setTokens("old-access", "old-refresh");
      setTokens("new-access", "new-refresh");
      expect(getAccessToken()).toBe("new-access");
      expect(getRefreshToken()).toBe("new-refresh");
    });
  });

  describe("clearTokens", () => {
    it("removes both tokens from storage", () => {
      setTokens("access", "refresh");
      clearTokens();
      expect(getAccessToken()).toBeNull();
      expect(getRefreshToken()).toBeNull();
    });

    it("is safe to call when no tokens exist", () => {
      expect(() => clearTokens()).not.toThrow();
    });
  });

  describe("isAccessTokenExpired", () => {
    it("returns true when no token is stored", () => {
      expect(isAccessTokenExpired()).toBe(true);
    });

    it("returns false when token is still valid", () => {
      const future = Math.floor(Date.now() / 1000) + 3600; // 1 hour from now
      mockJwtDecode.mockReturnValue({ exp: future, sub: "abc", iat: 0, type: "access" });
      setTokens("valid-token", "refresh");
      expect(isAccessTokenExpired()).toBe(false);
    });

    it("returns true when token has expired", () => {
      const past = Math.floor(Date.now() / 1000) - 3600; // 1 hour ago
      mockJwtDecode.mockReturnValue({ exp: past, sub: "abc", iat: 0, type: "access" });
      setTokens("expired-token", "refresh");
      expect(isAccessTokenExpired()).toBe(true);
    });

    it("returns true when jwtDecode throws", () => {
      mockJwtDecode.mockImplementation(() => {
        throw new Error("Invalid token");
      });
      setTokens("garbage", "refresh");
      expect(isAccessTokenExpired()).toBe(true);
    });
  });

  describe("hasToken", () => {
    it("returns true when access token exists", () => {
      setTokens("some-token", "refresh");
      expect(hasToken()).toBe(true);
    });

    it("returns false when no access token", () => {
      expect(hasToken()).toBe(false);
    });
  });
});
