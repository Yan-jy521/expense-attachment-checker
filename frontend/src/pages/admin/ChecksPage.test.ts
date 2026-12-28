import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import ChecksPage from "./ChecksPage.vue";
import { api } from "../../api/client";

vi.mock("../../api/client", () => ({
  api: { get: vi.fn(), post: vi.fn() },
}));

const mockedGet = api.get as unknown as ReturnType<typeof vi.fn>;
const mockedPost = api.post as unknown as ReturnType<typeof vi.fn>;

const rows = [
  {
    id: 1,
    employee_name: "张三",
    dept: "市场部",
    amount_cents: 128000,
    status: "passed",
    review_status: "none",
    ticket_no: "T-ABC123",
    attachment_count: 1,
    created_at: "2026-12-02T02:00:00+00:00",
  },
  {
    id: 2,
    employee_name: "李四",
    dept: "研发部",
    amount_cents: 5600,
    status: "draft",
    review_status: "none",
    ticket_no: null,
    created_at: "2026-12-02T03:00:00+00:00",
  },
];

const stats = {
  checks: 2,
  passed: 1,
  returned: 0,
  ticket_compare: {
    with_ticket: { total: 4, returned: 1, rate: 0.25 },
    without_ticket: { total: 3, returned: 2, rate: 0.6667 },
  },
  top_missing: [{ attach_key: "hotel_invoice", count: 3 }],
};

const materials = [
  {
    id: 9,
    attach_key: "hotel_invoice",
    attach_name: "住宿发票",
    thumb_url: "/api/admin/checks/1/attachments/9/thumb",
    file_url: "/api/admin/checks/1/attachments/9/file",
    invoice_no: "24312000000099887766",
  },
];

function routeGet(path: string) {
  if (path === "/api/admin/checks/1/attachments") return Promise.resolve(materials);
  if (path.startsWith("/api/admin/checks")) return Promise.resolve(rows);
  if (path.startsWith("/api/admin/stats")) return Promise.resolve(stats);
  return Promise.reject(new Error(`unexpected GET ${path}`));
}

async function mountPage() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/admin/checks", name: "admin-checks", component: ChecksPage },
      { path: "/t/:ticketNo", name: "ticket-verify", component: { template: "<div />" } },
    ],
  });
  await router.push("/admin/checks");
  await router.isReady();
  const wrapper = mount(ChecksPage, { global: { plugins: [router] } });
  await flushPromises();
  return wrapper;
}

describe("ChecksPage", () => {
  beforeEach(() => {
    mockedGet.mockReset();
    mockedPost.mockReset();
  });

  it("展示单据列表与统计", async () => {
    mockedGet.mockImplementation(routeGet);
    const wrapper = await mountPage();
    expect(mockedGet).toHaveBeenCalledWith("/api/admin/checks");
    expect(wrapper.text()).toContain("张三");
    expect(wrapper.text()).toContain("1,280.00");
    expect(wrapper.text()).toContain("T-ABC123");
    expect(wrapper.text()).toContain("近 7 天");
    expect(wrapper.text()).toContain("hotel_invoice");
    expect(wrapper.text()).toContain("退回率对比");
    expect(wrapper.text()).toContain("25%");
    expect(wrapper.text()).toContain("67%");
  });

  it("标记通过调用审核接口", async () => {
    mockedGet.mockImplementation(routeGet);
    mockedPost.mockResolvedValue({ ok: true });
    const wrapper = await mountPage();
    await wrapper.find('[data-approve="1"]').trigger("click");
    await flushPromises();
    expect(mockedPost).toHaveBeenCalledWith("/api/admin/checks/1/review", {
      review_status: "approved",
      reason: "",
    });
  });

  it("退回需要填写原因", async () => {
    mockedGet.mockImplementation(routeGet);
    mockedPost.mockResolvedValue({ ok: true });
    const wrapper = await mountPage();
    await wrapper.find('[data-return="2"]').trigger("click");
    await flushPromises();
    await wrapper.find('[data-reason="2"]').setValue("住宿发票缺失");
    await wrapper.find('[data-confirm-return="2"]').trigger("click");
    await flushPromises();
    expect(mockedPost).toHaveBeenCalledWith("/api/admin/checks/2/review", {
      review_status: "returned",
      reason: "住宿发票缺失",
    });
  });

  it("可以打开并查看单据材料", async () => {
    mockedGet.mockImplementation(routeGet);
    const wrapper = await mountPage();
    await wrapper.find('[data-attach="1"]').trigger("click");
    await flushPromises();
    expect(mockedGet).toHaveBeenCalledWith("/api/admin/checks/1/attachments");
    const modal = wrapper.find('[data-field="materials-modal"]');
    expect(modal.exists()).toBe(true);
    expect(modal.text()).toContain("住宿发票");
    const link = modal.find("a.material-open");
    expect(String(link.attributes("href"))).toContain("/api/admin/checks/1/attachments/9/file");
    await modal.find('[data-close-materials]').trigger("click");
    expect(wrapper.find('[data-field="materials-modal"]').exists()).toBe(false);
  });
});
