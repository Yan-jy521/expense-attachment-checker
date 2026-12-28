import { describe, expect, it, vi } from "vitest";
import { makeAuthGuard } from "./auth";

function loc(path: string, requiresAuth: boolean) {
  return { path, fullPath: path, meta: { requiresAuth } } as any;
}

describe("makeAuthGuard", () => {
  it("公开路由直接放行且不请求 /me", async () => {
    const ensure = vi.fn();
    const guard = makeAuthGuard(ensure);
    await expect(guard(loc("/admin/login", false))).resolves.toBe(true);
    expect(ensure).not.toHaveBeenCalled();
  });

  it("已登录时放行受保护路由", async () => {
    const guard = makeAuthGuard(async () => ({ id: 1, username: "demo", company_id: 1 }));
    await expect(guard(loc("/admin/checks", true))).resolves.toBe(true);
  });

  it("未登录时跳登录页并带 redirect", async () => {
    const guard = makeAuthGuard(async () => null);
    const result = await guard(loc("/admin/checks", true));
    expect(result).toEqual({ name: "admin-login", query: { redirect: "/admin/checks" } });
  });
});
