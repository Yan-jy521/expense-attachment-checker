import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import AdminLayout from "./AdminLayout.vue";
import { logout } from "../../lib/auth";

vi.mock("../../lib/auth", () => ({
  logout: vi.fn(),
  currentUser: { value: { id: 1, username: "demo", company_id: 1 } },
}));

const mockedLogout = logout as unknown as ReturnType<typeof vi.fn>;

async function mountLayout() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/admin/login", name: "admin-login", component: { template: "<div />" } },
      {
        path: "/admin",
        component: AdminLayout,
        children: [
          { path: "checks", name: "admin-checks", component: { template: "<div>checks</div>" } },
          { path: "config", name: "admin-config", component: { template: "<div>config</div>" } },
        ],
      },
    ],
  });
  await router.push("/admin/checks");
  await router.isReady();
  const push = vi.spyOn(router, "push");
  const wrapper = mount(AdminLayout, { global: { plugins: [router] } });
  await flushPromises();
  return { wrapper, push };
}

describe("AdminLayout", () => {
  beforeEach(() => {
    mockedLogout.mockReset();
  });

  it("渲染导航项", async () => {
    const { wrapper } = await mountLayout();
    expect(wrapper.text()).toContain("单据记录");
    expect(wrapper.text()).toContain("规则配置");
  });

  it("退出登录后回到登录页", async () => {
    mockedLogout.mockResolvedValue(undefined);
    const { wrapper, push } = await mountLayout();
    await wrapper.find('[data-field="logout"]').trigger("click");
    await flushPromises();
    expect(mockedLogout).toHaveBeenCalled();
    expect(push).toHaveBeenCalledWith("/admin/login");
  });
});
