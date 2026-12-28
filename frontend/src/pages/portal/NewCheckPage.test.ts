import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import NewCheckPage from "./NewCheckPage.vue";
import { api } from "../../api/client";

vi.mock("../../api/client", () => ({
  api: { post: vi.fn() },
}));

const mockedPost = api.post as unknown as ReturnType<typeof vi.fn>;

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/p/:token", name: "portal-home", component: { template: "<div />" } },
      { path: "/p/:token/new", name: "check-new", component: NewCheckPage },
      { path: "/p/:token/checks/:id", name: "check-detail", component: { template: "<div />" } },
    ],
  });
}

async function mountPage(token = "tok", typeId = 1, code = "travel") {
  const router = makeRouter();
  await router.push(`/p/${token}/new?type=${typeId}&name=%E5%B7%AE%E6%97%85&code=${code}`);
  await router.isReady();
  const push = vi.spyOn(router, "push");
  const wrapper = mount(NewCheckPage, { props: { token }, global: { plugins: [router] } });
  await flushPromises();
  return { wrapper, push };
}

describe("NewCheckPage", () => {
  beforeEach(() => {
    mockedPost.mockReset();
  });

  it("填写姓名与金额后提交并跳到清单页", async () => {
    mockedPost.mockResolvedValue({ check_id: 42, access_token: "abc123" });
    const { wrapper, push } = await mountPage();

    await wrapper.find('[data-field="employee_name"]').setValue("张三");
    await wrapper.find('[data-field="dept"]').setValue("市场部");
    await wrapper.find('[data-field="amount"]').setValue("1280");
    await wrapper.find('[data-field="note"]').setValue("客户拜访");
    await wrapper.find('[data-field="submit"]').trigger("click");
    await flushPromises();

    expect(mockedPost).toHaveBeenCalledWith(
      "/api/portal/tok/checks",
      expect.objectContaining({
        employee_name: "张三",
        dept: "市场部",
        amount_cents: 128000,
        note: "客户拜访",
        expense_type_codes: ["travel"],
        people: 1,
      }),
    );
    expect(push).toHaveBeenCalledWith("/p/tok/checks/42?access=abc123");
  });

  it("姓名为空时不提交", async () => {
    const { wrapper, push } = await mountPage();
    await wrapper.find('[data-field="amount"]').setValue("100");
    await wrapper.find('[data-field="submit"]').trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("请填写姓名");
    expect(mockedPost).not.toHaveBeenCalled();
    expect(push).not.toHaveBeenCalled();
  });

  it("金额非法时不提交", async () => {
    const { wrapper } = await mountPage();
    await wrapper.find('[data-field="employee_name"]').setValue("李四");
    await wrapper.find('[data-field="amount"]').setValue("abc");
    await wrapper.find('[data-field="submit"]').trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("请填写正确的金额");
    expect(mockedPost).not.toHaveBeenCalled();
  });
});
