import { describe, expect, it } from "vitest";
import { router } from "./router";

describe("router", () => {
  it("员工自查链接解析出 token", () => {
    const resolved = router.resolve("/p/abc123");
    expect(resolved.name).toBe("portal-home");
    expect(resolved.params.token).toBe("abc123");
    expect(resolved.meta.layout).toBe("portal");
  });

  it("财务路由标记 requiresAuth", () => {
    expect(router.resolve("/admin/checks").meta.requiresAuth).toBe(true);
    expect(router.resolve("/admin/login").meta.requiresAuth).toBeFalsy();
  });

  it("未知路径落到 NotFound", () => {
    expect(router.resolve("/nope").name).toBe("not-found");
  });

  it("凭条页把票号作为 prop 传入", () => {
    const resolved = router.resolve("/t/T-ABC123");
    expect(resolved.name).toBe("ticket-verify");
    expect(resolved.params.ticketNo).toBe("T-ABC123");
    const record = router.getRoutes().find((r) => r.name === "ticket-verify");
    expect(record?.props.default).toBe(true);
  });
});
