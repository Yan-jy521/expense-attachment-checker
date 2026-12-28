import { flushPromises, mount } from "@vue/test-utils";
import { beforeEach, describe, expect, it, vi } from "vitest";
import ConfigPage from "./ConfigPage.vue";
import { api } from "../../api/client";

vi.mock("../../api/client", () => ({
  api: { get: vi.fn(), put: vi.fn(), post: vi.fn(), del: vi.fn() },
}));

const mockedGet = api.get as unknown as ReturnType<typeof vi.fn>;
const mockedPut = api.put as unknown as ReturnType<typeof vi.fn>;

const types = [
  {
    id: 3,
    code: "travel",
    name: "差旅费",
    rules: [
      {
        id: 11,
        attach_key: "hotel_invoice",
        attach_name: "住宿发票",
        min_count: 2,
        allow_later: false,
        require_upload: true,
        depends_on: "nights",
      },
    ],
  },
  {
    id: 4,
    code: "traffic",
    name: "交通费",
    rules: [],
  },
];

const settings = {
  hotel_limit_cents: 48000,
  meal_limit_cents: 5000,
  entertainment_limit_cents: 20000,
  days_check_enabled: true,
  company_name: "演示公司",
};

function routeGet(path: string) {
  if (path === "/api/admin/expense-types") return Promise.resolve(types);
  if (path === "/api/admin/settings") return Promise.resolve(settings);
  if (path === "/api/admin/portal-link")
    return Promise.resolve({ url: "/p/tok-123", lan_url: "http://192.0.2.39:8000/p/tok-123" });
  if (path === "/api/admin/expense-types/3/rules") return Promise.resolve(types[0].rules);
  if (path === "/api/admin/expense-types/4/rules") return Promise.resolve([]);
  return Promise.reject(new Error(`unexpected GET ${path}`));
}

describe("ConfigPage", () => {
  beforeEach(() => {
    mockedGet.mockReset();
    mockedPut.mockReset();
  });

  it("加载费用类型、规则、阈值与门户链接", async () => {
    mockedGet.mockImplementation(routeGet);
    const wrapper = mount(ConfigPage);
    await flushPromises();

    expect(mockedGet).toHaveBeenCalledWith("/api/admin/expense-types");
    expect(wrapper.text()).toContain("差旅费");
    expect(wrapper.text()).toContain("交通费");
    const nameInput = wrapper.find("tbody input.text");
    expect((nameInput.element as HTMLInputElement).value).toBe("住宿发票");
    expect((wrapper.find('[data-field="min_count-hotel_invoice"]').element as HTMLInputElement).value).toBe("2");
    expect(wrapper.text()).toContain("http://192.0.2.39:8000/p/tok-123");
    const hotelInput = wrapper.find('[data-field="hotel_limit"]');
    expect((hotelInput.element as HTMLInputElement).value).toBe("480");
  });

  it("修改规则后保存", async () => {
    mockedGet.mockImplementation(routeGet);
    mockedPut.mockResolvedValue({ rules: [] });
    const wrapper = mount(ConfigPage);
    await flushPromises();

    await wrapper.find('[data-field="min_count-hotel_invoice"]').setValue("3");
    await wrapper.find('[data-field="save-rules"]').trigger("click");
    await flushPromises();

    const call = mockedPut.mock.calls.find((c) => String(c[0]).endsWith("/rules"));
    expect(call).toBeTruthy();
    expect(call![0]).toBe("/api/admin/expense-types/3/rules");
    expect((call![1] as any[])[0].min_count).toBe(3);
  });

  it("删除一条规则后保存只提交剩余的规则", async () => {
    mockedGet.mockImplementation(routeGet);
    mockedPut.mockResolvedValue({ rules: [] });
    const wrapper = mount(ConfigPage);
    await flushPromises();

    await wrapper.find('[data-field="add-rule"]').trigger("click");
    expect(wrapper.findAll("tbody tr")).toHaveLength(2);

    await wrapper.find('[data-delete="hotel_invoice"]').trigger("click");
    expect(wrapper.findAll("tbody tr")).toHaveLength(1);

    await wrapper.find('[data-field="save-rules"]').trigger("click");
    await flushPromises();

    const call = mockedPut.mock.calls.find((c) => String(c[0]).endsWith("/rules"));
    expect(call).toBeTruthy();
    const body = call![1] as any[];
    expect(body).toHaveLength(1);
    expect(body[0].attach_key.startsWith("custom_")).toBe(true);
  });

  it("修改阈值后保存为分", async () => {
    mockedGet.mockImplementation(routeGet);
    mockedPut.mockResolvedValue(settings);
    const wrapper = mount(ConfigPage);
    await flushPromises();

    await wrapper.find('[data-field="hotel_limit"]').setValue("500");
    await wrapper.find('[data-field="save-settings"]').trigger("click");
    await flushPromises();

    const call = mockedPut.mock.calls.find((c) => String(c[0]).endsWith("/settings"));
    expect(call).toBeTruthy();
    expect((call![1] as any).hotel_limit_cents).toBe(50000);
  });

  it("修改公司名后保存", async () => {
    mockedGet.mockImplementation(routeGet);
    mockedPut.mockResolvedValue({ ...settings, company_name: "新公司" });
    const wrapper = mount(ConfigPage);
    await flushPromises();

    const input = wrapper.find('[data-field="company-name"]');
    expect((input.element as HTMLInputElement).value).toBe("演示公司");
    await input.setValue("新公司");
    await wrapper.find('[data-field="save-company"]').trigger("click");
    await flushPromises();

    const call = mockedPut.mock.calls.find((c) => String(c[0]) === "/api/admin/settings");
    expect(call![1]).toEqual({ name: "新公司" });
    expect(wrapper.text()).toContain("已保存");
  });
});
