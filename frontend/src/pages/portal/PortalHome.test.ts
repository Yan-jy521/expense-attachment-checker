import { flushPromises, mount } from "@vue/test-utils";
import { beforeEach, describe, expect, it, vi } from "vitest";
import PortalHome from "./PortalHome.vue";
import { api } from "../../api/client";

vi.mock("../../api/client", () => ({
  api: { get: vi.fn() },
}));

const stubs = {
  RouterLink: { props: ["to"], template: "<a :href=\"to\"><slot /></a>" },
};

const mockedGet = api.get as unknown as ReturnType<typeof vi.fn>;

describe("PortalHome", () => {
  beforeEach(() => {
    mockedGet.mockReset();
  });

  it("加载后展示公司名与费用类型", async () => {
    mockedGet.mockResolvedValue({
      company_name: "示例公司",
      expense_types: [
        { id: 1, code: "travel", name: "差旅费" },
        { id: 2, code: "traffic", name: "交通费" },
      ],
    });
    const wrapper = mount(PortalHome, { props: { token: "tok" }, global: { stubs } });
    await flushPromises();
    expect(mockedGet).toHaveBeenCalledWith("/api/portal/tok");
    expect(wrapper.text()).toContain("示例公司");
    expect(wrapper.text()).toContain("差旅费");
    expect(wrapper.text()).toContain("交通费");
  });

  it("加载失败时提示并可重试", async () => {
    mockedGet.mockRejectedValueOnce(new Error("请求失败（404）")).mockResolvedValueOnce({
      company_name: "示例公司",
      expense_types: [],
    });
    const wrapper = mount(PortalHome, { props: { token: "bad" }, global: { stubs } });
    await flushPromises();
    expect(wrapper.text()).toContain("加载失败");
    const retry = wrapper.findAll("button").find((b) => b.text().includes("重试"));
    expect(retry).toBeTruthy();
    await retry!.trigger("click");
    await flushPromises();
    expect(wrapper.text()).toContain("示例公司");
  });
});
