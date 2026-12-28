import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import LoginPage from "./LoginPage.vue";
import { login, register } from "../../lib/auth";

vi.mock("../../lib/auth", () => ({
  login: vi.fn(),
  register: vi.fn(),
}));

const mockedLogin = login as unknown as ReturnType<typeof vi.fn>;
const mockedRegister = register as unknown as ReturnType<typeof vi.fn>;

describe("LoginPage", () => {
  beforeEach(() => {
    mockedLogin.mockReset();
    mockedRegister.mockReset();
  });

  it("输入账号密码后登录并进入单据页", async () => {
    mockedLogin.mockResolvedValue({ id: 1, username: "demo", company_id: 9 });
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [
        { path: "/admin/login", name: "admin-login", component: LoginPage },
        { path: "/admin/checks", name: "admin-checks", component: { template: "<div />" } },
      ],
    });
    await router.push("/admin/login");
    await router.isReady();
    const push = vi.spyOn(router, "push");
    const wrapper = mount(LoginPage, { global: { plugins: [router] } });

    await wrapper.find('[data-field="username"]').setValue("demo");
    await wrapper.find('[data-field="password"]').setValue("demo123");
    await wrapper.find('[data-field="submit"]').trigger("click");
    await flushPromises();

    expect(mockedLogin).toHaveBeenCalledWith("demo", "demo123");
    expect(push).toHaveBeenCalledWith("/admin/checks");
  });

  it("登录失败显示错误", async () => {
    mockedLogin.mockRejectedValue(new Error("账号或密码错误"));
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: "/admin/login", name: "admin-login", component: LoginPage }],
    });
    await router.push("/admin/login");
    await router.isReady();
    const wrapper = mount(LoginPage, { global: { plugins: [router] } });

    await wrapper.find('[data-field="username"]').setValue("demo");
    await wrapper.find('[data-field="password"]').setValue("bad");
    await wrapper.find('[data-field="submit"]').trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("账号或密码错误");
  });

  it("切换到注册模式，提交注册后进入单据页", async () => {
    mockedRegister.mockResolvedValue({ id: 2, username: "newbie", company_id: 9 });
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [
        { path: "/admin/login", name: "admin-login", component: LoginPage },
        { path: "/admin/checks", name: "admin-checks", component: { template: "<div />" } },
      ],
    });
    await router.push("/admin/login");
    await router.isReady();
    const push = vi.spyOn(router, "push");
    const wrapper = mount(LoginPage, { global: { plugins: [router] } });

    await wrapper.find('[data-field="show-register"]').trigger("click");
    expect(wrapper.find('[data-field="confirm-password"]').exists()).toBe(true);
    await wrapper.find('[data-field="username"]').setValue("newbie");
    await wrapper.find('[data-field="password"]').setValue("s3cretpw");
    await wrapper.find('[data-field="confirm-password"]').setValue("s3cretpw");
    await wrapper.find('[data-field="register"]').trigger("click");
    await flushPromises();

    expect(mockedRegister).toHaveBeenCalledWith("newbie", "s3cretpw");
    expect(push).toHaveBeenCalledWith("/admin/checks");
  });

  it("注册时两次密码不一致不提交", async () => {
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: "/admin/login", name: "admin-login", component: LoginPage }],
    });
    await router.push("/admin/login");
    await router.isReady();
    const wrapper = mount(LoginPage, { global: { plugins: [router] } });

    await wrapper.find('[data-field="show-register"]').trigger("click");
    await wrapper.find('[data-field="username"]').setValue("newbie");
    await wrapper.find('[data-field="password"]').setValue("s3cretpw");
    await wrapper.find('[data-field="confirm-password"]').setValue("different");
    await wrapper.find('[data-field="register"]').trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("两次输入的密码不一致");
    expect(mockedRegister).not.toHaveBeenCalled();
  });

  it("注册失败显示错误", async () => {
    mockedRegister.mockRejectedValue(new Error("用户名已被注册"));
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: "/admin/login", name: "admin-login", component: LoginPage }],
    });
    await router.push("/admin/login");
    await router.isReady();
    const wrapper = mount(LoginPage, { global: { plugins: [router] } });

    await wrapper.find('[data-field="show-register"]').trigger("click");
    await wrapper.find('[data-field="username"]').setValue("demo");
    await wrapper.find('[data-field="password"]').setValue("s3cretpw");
    await wrapper.find('[data-field="confirm-password"]').setValue("s3cretpw");
    await wrapper.find('[data-field="register"]').trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("用户名已被注册");
  });
});
