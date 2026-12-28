import { beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api/client";
import {
  currentUser,
  ensureUser,
  login,
  logout,
  register,
  resetAuthForTest,
} from "./auth";

vi.mock("../api/client", () => ({
  api: { get: vi.fn(), post: vi.fn() },
}));

const mockedGet = api.get as unknown as ReturnType<typeof vi.fn>;
const mockedPost = api.post as unknown as ReturnType<typeof vi.fn>;

describe("auth", () => {
  beforeEach(() => {
    mockedGet.mockReset();
    mockedPost.mockReset();
    resetAuthForTest();
  });

  it("登录成功写入当前用户", async () => {
    mockedPost.mockResolvedValue({ id: 1, username: "demo", company_id: 9 });
    const user = await login("demo", "demo123");
    expect(mockedPost).toHaveBeenCalledWith("/api/auth/login", { username: "demo", password: "demo123" });
    expect(user?.username).toBe("demo");
    expect(currentUser.value?.company_id).toBe(9);
  });

  it("ensureUser 只请求一次 /me 并缓存", async () => {
    mockedGet.mockResolvedValue({ id: 1, username: "demo", company_id: 9 });
    await ensureUser();
    await ensureUser();
    expect(mockedGet).toHaveBeenCalledTimes(1);
    expect(currentUser.value?.username).toBe("demo");
  });

  it("未登录时 ensureUser 返回 null", async () => {
    mockedGet.mockRejectedValue(new Error("未登录"));
    const user = await ensureUser();
    expect(user).toBeNull();
    expect(currentUser.value).toBeNull();
  });

  it("登出清空当前用户", async () => {
    mockedPost.mockResolvedValue({ ok: true });
    mockedGet.mockResolvedValue({ id: 1, username: "demo", company_id: 9 });
    await ensureUser();
    await logout();
    expect(currentUser.value).toBeNull();
  });

  it("注册成功写入当前用户", async () => {
    mockedPost.mockResolvedValue({ id: 2, username: "newbie", company_id: 9 });
    const user = await register("newbie", "s3cretpw");
    expect(mockedPost).toHaveBeenCalledWith("/api/auth/register", {
      username: "newbie",
      password: "s3cretpw",
    });
    expect(user.username).toBe("newbie");
    expect(currentUser.value?.company_id).toBe(9);
  });
});
