import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import CheckPage from "./CheckPage.vue";
import { api } from "../../api/client";

vi.mock("../../api/client", () => ({
  api: { get: vi.fn(), post: vi.fn(), upload: vi.fn() },
}));

const mockedGet = api.get as unknown as ReturnType<typeof vi.fn>;
const mockedPost = api.post as unknown as ReturnType<typeof vi.fn>;
const mockedUpload = api.upload as unknown as ReturnType<typeof vi.fn>;

function detail(status = "draft") {
  return {
    id: 7,
    employee_name: "张三",
    dept: "市场部",
    amount_cents: 128000,
    status,
    ticket_no: null,
    trip_days: 2,
    hotel_nights: 2,
    people: 0,
    items: [
      {
        expense_type_id: 3,
        expense_type_name: "差旅费",
        attach_key: "hotel_invoice",
        attach_name: "住宿发票",
        min_count: 2,
        allow_later: false,
        require_upload: true,
        depends_on: "nights",
        present_count: 0,
        note: "",
        exception_owner: "",
      },
      {
        expense_type_id: 3,
        expense_type_name: "差旅费",
        attach_key: "itinerary",
        attach_name: "出差行程单",
        min_count: 1,
        allow_later: false,
        require_upload: false,
        depends_on: "none",
        present_count: 0,
        note: "",
        exception_owner: "",
      },
    ],
    attachments: [],
  };
}

async function mountPage(id = "7") {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/p/:token", name: "portal-home", component: { template: "<div />" } },
      { path: "/p/:token/checks/:id", name: "check-detail", component: CheckPage },
      { path: "/t/:ticketNo", name: "ticket-verify", component: { template: "<div />" } },
    ],
  });
  await router.push(`/p/tok/checks/${id}?access=abc123`);
  await router.isReady();
  const wrapper = mount(CheckPage, { props: { token: "tok", id }, global: { plugins: [router] } });
  await flushPromises();
  return wrapper;
}

describe("CheckPage", () => {
  beforeEach(() => {
    mockedGet.mockReset();
    mockedPost.mockReset();
    mockedUpload.mockReset();
  });

  it("加载后展示材料与数量", async () => {
    mockedGet.mockResolvedValue(detail());
    const wrapper = await mountPage();
    expect(mockedGet).toHaveBeenCalledWith("/api/checks/7?access=abc123");
    expect(wrapper.text()).toContain("住宿发票");
    expect(wrapper.text()).toContain("0/2");
    expect(wrapper.text()).toContain("出差行程单");
  });

  it("增加数量后保存并检查，展示缺项", async () => {
    mockedGet.mockResolvedValue(detail());
    mockedPost.mockImplementation((path: string) => {
      if (path.includes("/items")) return Promise.resolve({ ok: true });
      return Promise.resolve({
        status: "draft",
        missing: [{ attach_key: "hotel_invoice", attach_name: "住宿发票", required: 2, present: 1, reason: "住宿发票需 2 份，已附 1 份，缺 1 份" }],
        exceptions: [],
        warnings: [],
      });
    });
    const wrapper = await mountPage();

    await wrapper.find('[data-plus="hotel_invoice"]').trigger("click");
    await wrapper.find('[data-field="evaluate"]').trigger("click");
    await flushPromises();

    const itemsCall = mockedPost.mock.calls.find((c) => String(c[0]).includes("/items"));
    expect(itemsCall).toBeTruthy();
    expect((itemsCall![1] as any).items.some((i: any) => i.attach_key === "hotel_invoice" && i.present_count === 1)).toBe(true);
    expect(mockedPost).toHaveBeenCalledWith("/api/checks/7/evaluate?access=abc123");
    expect(wrapper.text()).toContain("还缺 1 项");
    expect(wrapper.text()).toContain("住宿发票");
  });

  it("材料齐全后展示凭条入口", async () => {
    mockedGet.mockResolvedValue(detail());
    mockedPost.mockImplementation((path: string) => {
      if (path.includes("/items")) return Promise.resolve({ ok: true });
      return Promise.resolve({
        status: "passed",
        ticket_no: "T-ABC123",
        missing: [],
        exceptions: [],
        warnings: [],
      });
    });
    const wrapper = await mountPage();
    await wrapper.find('[data-field="evaluate"]').trigger("click");
    await flushPromises();
    expect(wrapper.text()).toContain("材料齐全");
    const link = wrapper.find('a[href="/t/T-ABC123"]');
    expect(link.exists()).toBe(true);
  });

  it("上传照片时把 attach_key 放进表单", async () => {
    mockedGet.mockResolvedValue(detail());
    mockedPost.mockResolvedValue({ ok: true });
    mockedUpload.mockResolvedValue({
      id: 1,
      thumb_url: "/api/checks/7/attachments/1/thumb?access=abc123",
      file_url: "/api/checks/7/attachments/1/file?access=abc123",
      ocr_status: "ok",
      invoice_no: "24312000000099887766",
      invoice_date: "2026-11-20",
      invoice_amount_cents: 128000,
      buyer_name: "示例科技有限公司",
      seller_name: "某某酒店管理有限公司",
    });
    const wrapper = await mountPage();

    const input = wrapper.find('[data-upload="hotel_invoice"]');
    const file = new File(["fake"], "a.png", { type: "image/png" });
    Object.defineProperty(input.element, "files", { value: [file], configurable: true });
    await input.trigger("change");
    await flushPromises();

    expect(mockedUpload).toHaveBeenCalledTimes(1);
    const [url, sentFile, fields] = mockedUpload.mock.calls[0];
    expect(String(url)).toContain("/api/checks/7/attachments");
    expect(String(url)).toContain("access=abc123");
    expect(sentFile).toBe(file);
    expect(fields).toEqual({ attach_key: "hotel_invoice" });
    expect(wrapper.text()).toContain("1/2");
    const img = wrapper.find(".thumbs img");
    expect(img.exists()).toBe(true);
    expect(String(img.attributes("src"))).toContain("/api/checks/7/attachments/1/thumb");
    expect(String(img.attributes("src"))).toContain("access=abc123");
    const link = wrapper.find(".thumbs a.thumb-link");
    expect(link.exists()).toBe(true);
    expect(String(link.attributes("href"))).toContain("/api/checks/7/attachments/1/file");
    expect(String(link.attributes("href"))).toContain("access=abc123");
    expect(String(link.attributes("href")).match(/access=/g)?.length).toBe(1);
  });

  it("加载已有附件时显示缩略图", async () => {
    const data = detail();
    data.attachments = [
      {
        id: 9,
        attach_key: "hotel_invoice",
        thumb_url: "/api/checks/7/attachments/9/thumb",
        file_url: "/api/checks/7/attachments/9/file",
        ocr_status: "ok",
        invoice_no: "24312000000099887766",
        invoice_amount_cents: 128000,
      },
    ];
    mockedGet.mockResolvedValue(data);
    const wrapper = await mountPage();
    const imgs = wrapper.findAll(".thumbs img");
    expect(imgs.length).toBe(1);
    expect(String(imgs[0].attributes("src"))).toContain("/api/checks/7/attachments/9/thumb");
    expect(String(imgs[0].attributes("src"))).toContain("access=abc123");
    const link = wrapper.find(".thumbs a.thumb-link");
    expect(String(link.attributes("href"))).toContain("/api/checks/7/attachments/9/file");
    expect(String(link.attributes("href"))).toContain("access=abc123");
    expect(String(link.attributes("href")).match(/access=/g)?.length).toBe(1);
    expect(wrapper.text()).toContain("发票号 24312000000099887766");
  });
});
