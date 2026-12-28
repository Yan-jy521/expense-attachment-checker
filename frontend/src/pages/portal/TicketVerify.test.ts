import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import TicketVerify from "./TicketVerify.vue";
import { api } from "../../api/client";

vi.mock("../../api/client", () => ({
  api: { get: vi.fn() },
}));

const mockedGet = api.get as unknown as ReturnType<typeof vi.fn>;

function snapshot() {
  return {
    ticket_no: "T-ABC123",
    company: "示例公司",
    employee: "张三",
    dept: "市场部",
    amount_cents: 128000,
    expense_type_name: "差旅费",
    note: "客户拜访",
    verify_code: "A1B2C3",
    created_at: "2026-12-02T03:00:00+00:00",
    items: [
      { attach_key: "hotel_invoice", attach_name: "住宿发票", expense_type_name: "差旅费", present_count: 2, min_count: 2 },
      { attach_key: "itinerary", attach_name: "出差行程单", expense_type_name: "差旅费", present_count: 1, min_count: 1 },
    ],
    warnings: [{ code: "hotel_over_limit", message: "住宿费超过公司标准 480 元/晚" }],
    exceptions: [],
  };
}

async function mountPage(ticketNo = "T-ABC123") {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/", name: "index", component: { template: "<div />" } },
      { path: "/t/:ticketNo", name: "ticket-verify", component: TicketVerify },
    ],
  });
  await router.push(`/t/${ticketNo}`);
  await router.isReady();
  const wrapper = mount(TicketVerify, { props: { ticketNo }, global: { plugins: [router] } });
  await flushPromises();
  return wrapper;
}

describe("TicketVerify", () => {
  beforeEach(() => {
    mockedGet.mockReset();
  });

  it("展示凭条关键信息与材料明细", async () => {
    mockedGet.mockResolvedValue(snapshot());
    const wrapper = await mountPage();
    expect(mockedGet).toHaveBeenCalledWith("/api/tickets/T-ABC123");
    expect(wrapper.text()).toContain("示例公司");
    expect(wrapper.text()).toContain("张三");
    expect(wrapper.text()).toContain("1,280.00");
    expect(wrapper.text()).toContain("住宿发票");
    expect(wrapper.text()).toContain("2/2");
    expect(wrapper.text()).toContain("住宿费超过公司标准");
    expect(wrapper.text()).toContain("T-ABC123");
    expect(wrapper.text()).toContain("客户拜访");
    expect(wrapper.text()).toContain("A1B2C3");
  });

  it("凭条不存在时给出提示", async () => {
    mockedGet.mockRejectedValue(new Error("凭条不存在"));
    const wrapper = await mountPage("T-NONE");
    expect(wrapper.text()).toContain("凭条不存在");
  });
});
