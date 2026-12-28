<template>
  <div class="checks-page">
    <header class="page-head">
      <div class="head-copy">
        <span class="page-kicker">工作台 / 单据记录</span>
        <h1>单据记录</h1>
        <p class="sub">员工自查通过后附凭条提交；财务在这里核验并标记结果</p>
        <div class="head-meta">
          <span><i />数据已同步</span>
          <span>展示最近 7 天经营概况</span>
        </div>
      </div>
      <div class="head-actions">
        <span class="pending-pill"><i />待审核 {{ pendingCount }} 单</span>
        <button type="button" class="btn head-refresh" @click="load">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M20 11a8 8 0 1 0-2.3 5.7M20 5v6h-6" />
          </svg>
          刷新数据
        </button>
      </div>
    </header>

    <section class="kpi-grid">
      <div class="kpi kpi-total">
        <div class="kpi-top">
          <span class="kpi-label">近 7 天单据</span>
          <span class="kpi-icon blue">
            <svg viewBox="0 0 24 24"><path d="M5 4h14v16H5zM8 8h8M8 12h8M8 16h5" /></svg>
          </span>
        </div>
        <b class="kpi-value">{{ stats?.checks ?? 0 }}</b>
        <span class="kpi-foot">含全部自查状态</span>
      </div>

      <div class="kpi kpi-passed">
        <div class="kpi-top">
          <span class="kpi-label">自查通过</span>
          <span class="kpi-icon green">
            <svg viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5" /></svg>
          </span>
        </div>
        <b class="kpi-value green-text">{{ stats?.passed ?? 0 }}</b>
        <span class="kpi-foot">材料齐全、可出凭条</span>
      </div>

      <div class="kpi kpi-returned">
        <div class="kpi-top">
          <span class="kpi-label">财务退回</span>
          <span class="kpi-icon red">
            <svg viewBox="0 0 24 24"><path d="M12 8v5M12 16.5h.01M4.5 12a7.5 7.5 0 1 0 15 0 7.5 7.5 0 0 0-15 0Z" /></svg>
          </span>
        </div>
        <b class="kpi-value red-text">{{ stats?.returned ?? 0 }}</b>
        <span class="kpi-foot">近 7 天标记退回</span>
      </div>

      <div class="kpi compare">
        <div class="kpi-top">
          <span class="kpi-label">退回率对比</span>
          <span class="kpi-tag">凭条效果</span>
        </div>
        <div class="compare-row good">
          <div class="compare-meta">
            <span>有凭条</span>
            <em>{{ stats?.ticket_compare?.with_ticket?.total ?? 0 }} 单</em>
          </div>
          <b>{{ percent(stats?.ticket_compare?.with_ticket?.rate) }}</b>
          <span class="compare-track">
            <i :style="{ width: rateWidth(stats?.ticket_compare?.with_ticket?.rate) }" />
          </span>
        </div>
        <div class="compare-row risk">
          <div class="compare-meta">
            <span>无凭条</span>
            <em>{{ stats?.ticket_compare?.without_ticket?.total ?? 0 }} 单</em>
          </div>
          <b>{{ percent(stats?.ticket_compare?.without_ticket?.rate) }}</b>
          <span class="compare-track">
            <i :style="{ width: rateWidth(stats?.ticket_compare?.without_ticket?.rate) }" />
          </span>
        </div>
        <p
          v-if="!((stats?.ticket_compare?.with_ticket?.total ?? 0) + (stats?.ticket_compare?.without_ticket?.total ?? 0))"
          class="kpi-foot"
        >
          还没有审核记录
        </p>
      </div>
    </section>

    <section class="card missing-card">
      <div class="missing-head">
        <div>
          <span class="missing-kicker">材料风险洞察</span>
          <h2>缺项 TOP</h2>
        </div>
        <span class="missing-sub">近 7 天员工最常缺的材料</span>
      </div>
      <div v-if="(stats?.top_missing ?? []).length" class="missing-list">
        <div v-for="(item, index) in stats?.top_missing ?? []" :key="item.attach_key" class="missing-item">
          <span class="missing-rank">{{ String(index + 1).padStart(2, "0") }}</span>
          <div class="missing-content">
            <div class="missing-row">
              <b>{{ item.attach_name ?? item.attach_key }}</b>
              <span>{{ item.count }} 次</span>
            </div>
            <span class="missing-track">
              <i :style="{ width: missingWidth(item.count) }" />
            </span>
          </div>
        </div>
      </div>
      <span v-else class="muted missing-empty">暂无缺项记录，当前材料准备情况良好。</span>
    </section>

    <section class="card table-card">
      <div class="toolbar">
        <div class="toolbar-title">
          <h2>单据明细</h2>
          <span class="hint">共 {{ filteredRows.length }} 单</span>
        </div>
        <div class="filters">
          <label class="search-box">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="11" cy="11" r="6.5" />
              <path d="m16 16 4 4" />
            </svg>
            <input v-model="keyword" aria-label="搜索经办人或凭条号" placeholder="搜索经办人 / 凭条号" />
          </label>
          <select v-model="statusFilter" class="status-filter" aria-label="自查状态筛选">
            <option value="all">全部状态</option>
            <option value="passed">已通过</option>
            <option value="draft">未完成</option>
            <option value="returned">已退回</option>
          </select>
          <input v-model="date" type="date" data-field="date" class="date" />
          <button type="button" class="btn" data-field="refresh" @click="load">查询</button>
        </div>
        <span v-if="message" class="message">{{ message }}</span>
      </div>

      <div class="table-scroll">
        <table class="table">
          <thead>
            <tr>
              <th>提交时间</th>
              <th>经办人</th>
              <th class="num">金额（元）</th>
              <th>自查状态</th>
              <th>凭条号</th>
              <th>材料</th>
              <th class="right">审核</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in filteredRows" :key="row.id">
              <td class="time" data-label="提交时间">{{ formatTime(row.created_at) }}</td>
              <td data-label="经办人">
                <span class="person">{{ row.employee_name }}</span>
                <span v-if="row.dept" class="dept">{{ row.dept }}</span>
              </td>
              <td class="num amount" data-label="金额">{{ centsToYuan(row.amount_cents) }}</td>
              <td data-label="自查状态">
                <span class="badge" :class="row.status">{{ checkStatusText(row.status) }}</span>
              </td>
              <td data-label="凭条号">
                <RouterLink v-if="row.ticket_no" :to="`/t/${row.ticket_no}`" class="ticket">
                  {{ row.ticket_no }}
                </RouterLink>
                <span v-else class="muted">—</span>
              </td>
              <td data-label="材料">
                <button
                  v-if="row.attachment_count"
                  type="button"
                  class="material-link"
                  :data-attach="row.id"
                  @click="openMaterials(row.id, row.employee_name)"
                >
                  查看 {{ row.attachment_count }} 张
                </button>
                <span v-else class="muted">—</span>
              </td>
              <td class="actions" data-label="审核">
                <template v-if="row.review_status === 'none'">
                  <button type="button" class="act ok" :data-approve="row.id" @click="approve(row.id)">
                    通过
                  </button>
                  <button type="button" class="act warn" :data-return="row.id" @click="startReturn(row.id)">
                    退回
                  </button>
                  <div v-if="returningId === row.id" class="return-box">
                    <input v-model="reason" :data-reason="row.id" placeholder="退回原因" maxlength="120" />
                    <button type="button" class="act" :data-confirm-return="row.id" @click="confirmReturn(row.id)">
                      确认
                    </button>
                  </div>
                </template>
                <span v-else class="badge" :class="row.review_status === 'approved' ? 'passed' : 'returned'">
                  {{ row.review_status === "approved" ? "已通过" : "已退回" }}
                </span>
              </td>
            </tr>
            <tr v-if="!filteredRows.length" class="empty-row">
              <td colspan="7" class="empty">
                <span>∅</span>
                <b>没有符合条件的单据</b>
                <small>可以清空搜索或换一个日期再查询</small>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="loadError" class="error-state">
        <span>!</span>
        <p>{{ loadError }}</p>
        <button type="button" class="btn" @click="load">重新加载</button>
      </div>
    </section>

    <div v-if="materialsOpen" class="modal-mask" data-field="materials-modal" @click.self="closeMaterials">
      <div class="modal">
        <header class="modal-head">
          <h3>{{ materialsTitle }}</h3>
          <button type="button" class="modal-close" data-close-materials @click="closeMaterials">×</button>
        </header>
        <p v-if="materialsLoading" class="muted">正在加载…</p>
        <p v-else-if="materialsError" class="error">{{ materialsError }}</p>
        <p v-else-if="!materials.length" class="muted">这张单据还没有上传材料</p>
        <ul v-else class="material-list">
          <li v-for="m in materials" :key="m.id">
            <a :href="m.file_url" target="_blank" rel="noopener" class="material-thumb" title="打开原文件">
              <img v-if="m.thumb_url" :src="m.thumb_url" :alt="m.attach_name" />
              <span v-else class="muted">无预览</span>
            </a>
            <div class="material-meta">
              <b>{{ m.attach_name }}</b>
              <span v-if="m.invoice_no" class="invoice-line">
                发票号 {{ m.invoice_no }}
                <template v-if="m.invoice_amount_cents"> · {{ centsToYuan(m.invoice_amount_cents) }} 元</template>
              </span>
              <span v-else-if="m.buyer_name" class="invoice-line">购买方 {{ m.buyer_name }}</span>
              <a :href="m.file_url" target="_blank" rel="noopener" class="material-open">打开原文件</a>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { api } from "../../api/client";
import type { AdminAttachment, AdminCheckRow, AdminStats } from "../../api/types";
import { centsToYuan, checkStatusText } from "../../lib/format";

const rows = ref<AdminCheckRow[]>([]);
const stats = ref<AdminStats | null>(null);
const date = ref("");
const keyword = ref("");
const statusFilter = ref("all");
const returningId = ref<number | null>(null);
const reason = ref("");
const message = ref("");
const loadError = ref("");

const materialsOpen = ref(false);
const materials = ref<AdminAttachment[]>([]);
const materialsLoading = ref(false);
const materialsError = ref("");
const materialsTitle = ref("材料");

const pendingCount = computed(
  () => rows.value.filter((row) => row.review_status === "none").length,
);
const maxMissingCount = computed(() =>
  Math.max(1, ...(stats.value?.top_missing ?? []).map((item) => item.count)),
);
const filteredRows = computed(() => {
  const query = keyword.value.trim().toLowerCase();
  return rows.value.filter((row) => {
    const matchesStatus =
      statusFilter.value === "all" || row.status === statusFilter.value;
    const matchesKeyword =
      !query ||
      [row.employee_name, row.dept, row.ticket_no]
        .filter(Boolean)
        .some((value) => String(value).toLowerCase().includes(query));
    return matchesStatus && matchesKeyword;
  });
});

async function openMaterials(id: number, employee: string): Promise<void> {
  materialsOpen.value = true;
  materialsLoading.value = true;
  materialsError.value = "";
  materials.value = [];
  materialsTitle.value = `${employee} 的材料`;
  try {
    materials.value = await api.get<AdminAttachment[]>(`/api/admin/checks/${id}/attachments`);
  } catch (err) {
    materialsError.value = err instanceof Error ? err.message : "加载失败";
  } finally {
    materialsLoading.value = false;
  }
}

function closeMaterials(): void {
  materialsOpen.value = false;
}

function percent(rate: number | undefined): string {
  if (rate === undefined) {
    return "—";
  }
  return `${Math.round(rate * 100)}%`;
}

function rateWidth(rate: number | undefined): string {
  if (!rate) {
    return "0%";
  }
  return `${Math.max(8, Math.min(100, rate * 100))}%`;
}

function missingWidth(count: number): string {
  return `${Math.max(12, Math.round((count / maxMissingCount.value) * 100))}%`;
}

function formatTime(iso: string): string {
  const value = new Date(iso);
  if (Number.isNaN(value.getTime())) {
    return iso;
  }
  return value.toLocaleString("zh-CN", {
    timeZone: "Asia/Shanghai",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

async function load(): Promise<void> {
  loadError.value = "";
  message.value = "";
  returningId.value = null;
  const query = date.value ? `?date=${date.value}` : "";
  try {
    const [list, summary] = await Promise.all([
      api.get<AdminCheckRow[]>(`/api/admin/checks${query}`),
      api.get<AdminStats>("/api/admin/stats?days=7"),
    ]);
    rows.value = list;
    stats.value = summary;
  } catch (err) {
    loadError.value = err instanceof Error ? err.message : "加载失败";
  }
}

async function approve(id: number): Promise<void> {
  try {
    await api.post(`/api/admin/checks/${id}/review`, { review_status: "approved", reason: "" });
    const row = rows.value.find((item) => item.id === id);
    if (row) {
      row.review_status = "approved";
    }
    message.value = "已标记通过";
  } catch (err) {
    message.value = err instanceof Error ? err.message : "操作失败";
  }
}

function startReturn(id: number): void {
  returningId.value = id;
  reason.value = "";
}

async function confirmReturn(id: number): Promise<void> {
  if (!reason.value.trim()) {
    message.value = "请填写退回原因";
    return;
  }
  try {
    await api.post(`/api/admin/checks/${id}/review`, {
      review_status: "returned",
      reason: reason.value.trim(),
    });
    const row = rows.value.find((item) => item.id === id);
    if (row) {
      row.review_status = "returned";
    }
    returningId.value = null;
    message.value = "已标记退回";
  } catch (err) {
    message.value = err instanceof Error ? err.message : "操作失败";
  }
}

onMounted(load);
</script>

<style scoped>
.checks-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* KPI */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.kpi {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  padding: 16px 18px 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 132px;
}

.kpi-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.kpi-label {
  font-size: 13px;
  color: var(--ink-2);
}

.kpi-icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: grid;
  place-items: center;
}

.kpi-icon svg {
  width: 16px;
  height: 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.kpi-icon.blue {
  background: var(--brand-050);
  color: var(--brand);
}

.kpi-icon.green {
  background: var(--success-bg);
  color: var(--success);
}

.kpi-icon.red {
  background: var(--danger-bg);
  color: var(--danger);
}

.kpi-value {
  font-size: 30px;
  font-weight: 700;
  line-height: 1;
  font-variant-numeric: tabular-nums;
  letter-spacing: 0.5px;
}

.kpi-value.green-text {
  color: #067647;
}

.kpi-value.red-text {
  color: #b42318;
}

.kpi-foot {
  font-size: 12px;
  color: var(--ink-3);
}

.kpi-tag {
  font-size: 11px;
  color: var(--brand-600);
  background: var(--brand-050);
  border-radius: 999px;
  padding: 2px 8px;
}

.compare {
  gap: 6px;
}

.compare-row {
  display: flex;
  align-items: baseline;
  gap: 8px;
  font-size: 13px;
  color: var(--ink-2);
}

.compare-row span {
  width: 48px;
}

.compare-row b {
  font-size: 20px;
  font-variant-numeric: tabular-nums;
}

.compare-row em {
  font-style: normal;
  font-size: 12px;
  color: var(--ink-3);
}

.red-text {
  color: #b42318;
}

/* Missing top */
.missing-card {
  padding: 16px 22px 18px;
}

.missing-head {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 12px;
}

.missing-head h2 {
  margin: 0;
  font-size: 15px;
  font-weight: 650;
}

.missing-head span {
  font-size: 12px;
  color: var(--ink-3);
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  min-height: 32px;
  align-items: center;
}

.chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 32px;
  padding: 0 12px;
  border-radius: 999px;
  background: var(--warn-bg);
  border: 1px solid #fde7c3;
  color: #b54708;
  font-size: 13px;
}

.chip-count {
  font-variant-numeric: tabular-nums;
  font-weight: 600;
}

/* Table */
.table-card {
  padding: 18px 22px 8px;
}

.toolbar {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.toolbar h2 {
  margin: 0 8px 0 0;
  font-size: 15px;
  font-weight: 650;
}

.date {
  height: 34px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 0 10px;
  font-size: 13px;
  font-family: inherit;
  color: var(--ink);
  background: var(--surface);
}

.hint {
  font-size: 12px;
  color: var(--ink-3);
}

.message {
  font-size: 12px;
  color: #067647;
  background: var(--success-bg);
  padding: 3px 10px;
  border-radius: 999px;
}

.table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.table th {
  text-align: left;
  font-weight: 500;
  color: var(--ink-3);
  font-size: 12px;
  padding: 10px 12px;
  background: var(--surface-2);
  border-bottom: 1px solid var(--line);
  white-space: nowrap;
}

.table th:first-child {
  border-radius: 10px 0 0 10px;
}

.table th:last-child {
  border-radius: 0 10px 10px 0;
}

.table td {
  padding: 12px;
  border-bottom: 1px solid var(--line-soft);
  vertical-align: middle;
}

.table tbody tr:hover {
  background: #fafbff;
}

.table .num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.table .right {
  text-align: right;
}

.time {
  color: var(--ink-3);
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.person {
  font-weight: 500;
}

.dept {
  margin-left: 6px;
  color: var(--ink-3);
  font-size: 12px;
}

.amount {
  font-weight: 600;
}

.ticket {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--brand-600);
  text-decoration: none;
  background: var(--brand-050);
  border-radius: 999px;
  padding: 2px 9px;
  white-space: nowrap;
}

.actions {
  text-align: right;
  white-space: nowrap;
}

.act {
  border: none;
  background: none;
  color: var(--brand);
  font-size: 13px;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 6px;
}

.act:hover {
  background: var(--brand-050);
}

.act.ok {
  color: #067647;
}

.act.ok:hover {
  background: var(--success-bg);
}

.act.warn {
  color: var(--danger);
}

.act.warn:hover {
  background: var(--danger-bg);
}

.return-box {
  display: inline-flex;
  gap: 6px;
  align-items: center;
  margin-left: 6px;
}

.return-box input {
  height: 30px;
  width: 150px;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 0 8px;
  font-size: 12px;
  font-family: inherit;
}

.empty {
  text-align: center;
  color: var(--ink-3);
  padding: 36px 0;
}

.error {
  color: var(--danger);
  font-size: 13px;
  margin: 10px 0;
}

.material-link {
  border: none;
  background: var(--brand-050);
  color: var(--brand-600);
  font-size: 12px;
  font-family: inherit;
  padding: 4px 10px;
  border-radius: 999px;
  cursor: pointer;
  white-space: nowrap;
}

.material-link:hover {
  background: #e3ebff;
}

/* 材料查看弹层 */
.modal-mask {
  position: fixed;
  inset: 0;
  background: rgba(16, 24, 40, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 50;
  padding: 24px;
}

.modal {
  width: min(680px, 100%);
  max-height: 78vh;
  overflow-y: auto;
  background: var(--surface);
  border-radius: 14px;
  box-shadow: 0 20px 50px rgba(16, 24, 40, 0.25);
  padding: 18px 20px 20px;
}

.modal-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.modal-head h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 650;
}

.modal-close {
  border: none;
  background: none;
  font-size: 20px;
  line-height: 1;
  color: var(--ink-3);
  cursor: pointer;
  padding: 2px 6px;
}

.material-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.material-list li {
  display: flex;
  gap: 14px;
  padding: 10px;
  border: 1px solid var(--line);
  border-radius: 10px;
  align-items: center;
}

.material-thumb {
  width: 72px;
  height: 72px;
  flex: 0 0 auto;
  border-radius: 8px;
  overflow: hidden;
  background: var(--surface-2);
  display: grid;
  place-items: center;
  font-size: 11px;
  text-decoration: none;
}

.material-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.material-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.material-meta b {
  font-size: 13px;
  font-weight: 600;
}

.invoice-line {
  font-size: 12px;
  color: var(--ink-2);
  font-variant-numeric: tabular-nums;
}

.material-open {
  font-size: 12px;
  color: var(--brand);
  text-decoration: none;
}

.material-open:hover {
  text-decoration: underline;
}

@media (max-width: 960px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .table-card {
    overflow-x: auto;
  }
}

/* Refined records workspace */
.page-head {
  align-items: center;
  margin-bottom: 20px;
}

.page-kicker {
  display: block;
  margin-bottom: 5px;
  color: var(--ink-3);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.6px;
}

.head-actions {
  display: flex;
  align-items: center;
  gap: 9px;
}

.pending-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  height: 34px;
  padding: 0 12px;
  border: 1px solid #f2dec0;
  border-radius: 9px;
  background: #fffaf1;
  color: #9a4e08;
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
}

.pending-pill i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--warn);
  box-shadow: 0 0 0 4px rgb(247 144 9 / 10%);
}

.head-refresh {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.head-refresh svg {
  width: 14px;
  height: 14px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.kpi-grid {
  gap: 12px;
}

.kpi {
  position: relative;
  overflow: hidden;
  min-height: 138px;
  padding: 17px 18px;
  border-color: #e4e8ef;
  background:
    radial-gradient(120px 90px at 100% 0%, rgb(47 91 234 / 4%), transparent 70%),
    var(--surface);
  transition:
    transform 0.2s var(--ease),
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.kpi:hover {
  transform: translateY(-2px);
  border-color: #d9e1f1;
  box-shadow: 0 14px 28px -24px rgb(16 24 40 / 42%);
}

.kpi-top {
  align-items: flex-start;
}

.kpi-label {
  padding-top: 2px;
  color: var(--ink-2);
  font-weight: 550;
}

.kpi-icon {
  width: 32px;
  height: 32px;
  border-radius: 10px;
}

.kpi-value {
  margin-top: 2px;
  font-size: 32px;
  letter-spacing: 0.2px;
}

.kpi-foot {
  margin-top: auto;
  line-height: 1.45;
}

.compare {
  gap: 4px;
}

.compare-row {
  gap: 7px;
}

.compare-row b {
  font-size: 18px;
}

.missing-card {
  padding: 16px 20px;
  border-color: #ebe8e1;
  background:
    radial-gradient(260px 120px at 100% 0%, rgb(247 144 9 / 5%), transparent 72%),
    var(--surface);
}

.missing-head {
  margin-bottom: 10px;
}

.chip {
  height: 30px;
  background: #fffaf0;
}

.table-card {
  padding: 18px 20px 10px;
}

.toolbar {
  align-items: center;
  gap: 12px;
  margin-bottom: 15px;
}

.toolbar-title {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-right: auto;
}

.toolbar h2 {
  margin: 0;
  font-size: 16px;
}

.filters {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 210px;
  height: 34px;
  padding: 0 10px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--ink-3);
  transition:
    border-color 0.15s ease,
    box-shadow 0.15s ease;
}

.search-box:focus-within {
  border-color: var(--brand);
  box-shadow: 0 0 0 3px rgb(47 91 234 / 9%);
}

.search-box svg {
  width: 14px;
  height: 14px;
  flex: none;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
}

.search-box input {
  width: 100%;
  min-width: 0;
  border: none;
  outline: none;
  background: transparent;
  color: var(--ink);
  font-size: 12px;
}

.search-box input::placeholder {
  color: #b2b9c5;
}

.status-filter {
  height: 34px;
  padding: 0 28px 0 10px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--ink-2);
  font-size: 12px;
  outline: none;
}

.status-filter:focus {
  border-color: var(--brand);
}

.date {
  height: 34px;
  font-size: 12px;
}

.message {
  width: 100%;
  margin: 0;
  padding: 7px 11px;
}

.table-scroll {
  overflow-x: auto;
  border: 1px solid #edf0f4;
  border-radius: 11px;
}

.table {
  min-width: 850px;
}

.table th {
  padding: 10px 12px;
  background: #f8f9fb;
  color: #7b8798;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.2px;
}

.table td {
  height: 58px;
  padding: 11px 12px;
}

.table tbody tr {
  transition: background 0.15s ease;
}

.table tbody tr:hover {
  background: #f8faff;
}

.time {
  color: #7e8998;
  font-size: 11px;
}

.person {
  font-weight: 600;
}

.dept {
  display: inline-flex;
  margin-left: 6px;
  padding: 2px 6px;
  border-radius: 5px;
  background: #f4f6f8;
  font-size: 9px;
}

.amount {
  color: var(--ink);
  font-size: 13px;
}

.ticket {
  padding: 3px 8px;
  font-size: 10px;
}

.material-link {
  padding: 5px 9px;
  font-size: 10px;
}

.actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 2px;
}

.act {
  padding: 5px 7px;
  font-size: 11px;
}

.act.ok {
  border: 1px solid #d2eddf;
  background: #fbfefc;
}

.act.warn {
  border: 1px solid #f5d7d3;
  background: #fffdfc;
}

.return-box {
  margin-left: 4px;
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  padding: 42px 0;
  line-height: 1.45;
}

.empty > span {
  width: 38px;
  height: 38px;
  margin-bottom: 5px;
  display: grid;
  place-items: center;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: var(--surface-2);
  color: #b4bcc8;
  font-size: 18px;
}

.empty > b {
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 600;
}

.empty > small {
  color: var(--ink-3);
  font-size: 10px;
}

.error-state {
  display: flex;
  align-items: center;
  gap: 9px;
  margin: 10px 0 0;
  padding: 9px 11px;
  border: 1px solid #f7d3cf;
  border-radius: 9px;
  background: var(--danger-bg);
}

.error-state > span {
  width: 18px;
  height: 18px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--danger);
  color: #fff;
  font-size: 10px;
  font-weight: 800;
}

.error-state p {
  flex: 1;
  margin: 0;
  color: var(--danger);
  font-size: 11px;
}

.error-state .btn {
  height: 30px;
  border-color: #f1c5c1;
  color: var(--danger);
}

.modal-mask {
  background: rgb(16 24 40 / 52%);
  backdrop-filter: blur(4px);
}

.modal {
  width: min(720px, 100%);
  border: 1px solid rgb(255 255 255 / 80%);
  border-radius: 18px;
  box-shadow: 0 28px 70px -24px rgb(16 24 40 / 55%);
  padding: 20px;
}

.modal-head {
  padding-bottom: 12px;
  border-bottom: 1px solid var(--line-soft);
}

.modal-close {
  width: 30px;
  height: 30px;
  border-radius: 8px;
}

.modal-close:hover {
  background: var(--surface-2);
  color: var(--ink);
}

.material-list li {
  padding: 11px;
  border-color: #e9edf2;
}

.material-thumb {
  width: 68px;
  height: 68px;
}

@media (max-width: 1160px) {
  .toolbar {
    align-items: flex-start;
  }

  .toolbar-title {
    width: 100%;
  }

  .filters {
    width: 100%;
  }
}

@media (max-width: 820px) {
  .page-head {
    align-items: flex-start;
  }

  .head-actions {
    flex-direction: column;
    align-items: flex-end;
  }

  .pending-pill,
  .head-refresh {
    height: 31px;
  }

  .table-card {
    padding: 16px 14px 10px;
    overflow: visible;
  }

  .filters {
    display: grid;
    grid-template-columns: 1fr 1fr;
  }

  .search-box {
    grid-column: 1 / -1;
    width: 100%;
  }

  .status-filter,
  .date {
    width: 100%;
  }

  .filters .btn {
    grid-column: 1 / -1;
  }

  .table-scroll {
    overflow: visible;
    border: none;
  }

  .table,
  .table tbody {
    display: block;
    min-width: 0;
    width: 100%;
  }

  .table thead {
    display: none;
  }

  .table tbody {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .table tbody tr {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 11px 16px;
    padding: 14px;
    border: 1px solid #e6eaf0;
    border-radius: 12px;
    background: var(--surface);
    box-shadow: 0 7px 20px -22px rgb(16 24 40 / 38%);
  }

  .table td {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 3px;
    height: auto;
    padding: 0;
    border: none;
  }

  .table td::before {
    content: attr(data-label);
    color: var(--ink-3);
    font-size: 9px;
    font-weight: 500;
  }

  .table .num {
    text-align: left;
  }

  .table td.actions {
    grid-column: 1 / -1;
    flex-direction: row;
    align-items: center;
    padding-top: 10px;
    border-top: 1px solid var(--line-soft);
  }

  .table td.actions::before {
    margin-right: auto;
  }

  .return-box {
    width: 100%;
  }

  .return-box input {
    flex: 1;
    width: auto;
    min-width: 0;
  }

  .table tr.empty-row,
  .table tbody tr:has(.empty) {
    display: block;
  }

  .table td.empty {
    align-items: center;
  }

  .table td.empty::before {
    display: none;
  }
}

@media (max-width: 560px) {
  .page-head {
    gap: 10px;
    margin-bottom: 16px;
  }

  .page-head h1 {
    font-size: 22px;
  }

  .page-head .sub {
    max-width: 280px;
    line-height: 1.55;
  }

  .head-actions .head-refresh {
    padding: 0 9px;
    font-size: 0;
  }

  .head-actions .head-refresh svg {
    width: 15px;
    height: 15px;
  }

  .pending-pill {
    padding: 0 9px;
    font-size: 10px;
  }

  .kpi-grid {
    gap: 9px;
  }

  .kpi {
    min-height: 124px;
    padding: 14px;
  }

  .kpi-value {
    font-size: 28px;
  }

  .kpi-foot {
    font-size: 10px;
  }

  .missing-card {
    padding: 14px;
  }

  .missing-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 2px;
  }

  .table tbody tr {
    gap: 10px 12px;
    padding: 13px;
  }

  .modal-mask {
    align-items: flex-end;
    padding: 10px;
  }

  .modal {
    max-height: 86vh;
    border-radius: 18px 18px 12px 12px;
  }
}

/* Dashboard visual refresh */
.checks-page {
  gap: 18px;
}

.checks-page .page-head {
  position: relative;
  overflow: hidden;
  align-items: flex-start;
  min-height: 142px;
  margin-bottom: 0;
  padding: 25px 27px 24px;
  border: 1px solid rgb(255 255 255 / 10%);
  border-radius: 22px;
  background:
    radial-gradient(260px 190px at 92% 4%, rgb(141 172 255 / 34%) 0%, transparent 70%),
    linear-gradient(128deg, #13245f 0%, #2146b7 52%, #4476ec 100%);
  box-shadow:
    0 22px 44px -30px rgb(18 43 115 / 65%),
    0 1px 0 rgb(255 255 255 / 12%) inset;
}

.checks-page .page-head::before {
  content: "";
  position: absolute;
  top: -72px;
  right: 128px;
  width: 190px;
  height: 190px;
  border: 1px solid rgb(255 255 255 / 11%);
  border-radius: 50%;
  box-shadow:
    0 0 0 30px rgb(255 255 255 / 3%),
    0 0 0 64px rgb(255 255 255 / 2%);
  pointer-events: none;
}

.checks-page .page-head::after {
  content: "";
  position: absolute;
  right: 0;
  bottom: 0;
  width: 44%;
  height: 3px;
  background: linear-gradient(90deg, transparent, #91adff 42%, #9de9ca);
  pointer-events: none;
}

.head-copy {
  position: relative;
  z-index: 1;
  min-width: 0;
}

.checks-page .page-kicker {
  margin-bottom: 8px;
  color: rgb(216 226 255 / 56%);
  letter-spacing: 0.9px;
}

.checks-page .page-head h1 {
  color: #fff;
  font-size: 28px;
  letter-spacing: -0.4px;
}

.checks-page .page-head .sub {
  max-width: 650px;
  margin-top: 7px;
  color: rgb(232 238 255 / 68%);
  line-height: 1.65;
}

.head-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 15px;
  color: rgb(226 234 255 / 54%);
  font-size: 10px;
}

.head-meta span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.head-meta i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #86f0bd;
  box-shadow: 0 0 0 4px rgb(134 240 189 / 12%);
}

.checks-page .head-actions {
  position: relative;
  z-index: 1;
  align-self: center;
  gap: 8px;
}

.checks-page .pending-pill {
  border-color: rgb(255 255 255 / 18%);
  background: rgb(255 255 255 / 11%);
  color: #fff;
  backdrop-filter: blur(8px);
}

.checks-page .pending-pill i {
  background: #ffd078;
  box-shadow: 0 0 0 4px rgb(255 208 120 / 14%);
}

.checks-page .head-refresh {
  border-color: rgb(255 255 255 / 20%);
  background: rgb(255 255 255 / 93%);
  color: #203e96;
  box-shadow: 0 10px 22px -16px rgb(0 19 76 / 70%);
}

.checks-page .head-refresh:hover {
  border-color: #fff;
  background: #fff;
  color: #17378f;
}

.kpi-grid {
  gap: 13px;
}

.kpi {
  overflow: hidden;
  min-height: 150px;
  padding: 19px 20px;
  border: 1px solid #e0e7f3;
  box-shadow: 0 10px 26px -28px rgb(20 43 105 / 38%);
}

.kpi::after {
  content: "";
  position: absolute;
  width: 96px;
  height: 96px;
  right: -42px;
  bottom: -54px;
  border: 1px solid currentColor;
  border-radius: 50%;
  opacity: 0.08;
  pointer-events: none;
}

.kpi-total {
  background:
    radial-gradient(170px 120px at 100% 0%, rgb(85 127 255 / 16%), transparent 72%),
    linear-gradient(150deg, #fff 0%, #edf3ff 100%);
  border-color: #d7e3ff;
  color: #315feb;
}

.kpi-passed {
  background:
    radial-gradient(170px 120px at 100% 0%, rgb(48 199 125 / 13%), transparent 72%),
    linear-gradient(150deg, #fff 0%, #eaf9f1 100%);
  border-color: #d6eddf;
  color: #12a565;
}

.kpi-returned {
  background:
    radial-gradient(170px 120px at 100% 0%, rgb(247 93 80 / 11%), transparent 72%),
    linear-gradient(150deg, #fff 0%, #fff0ee 100%);
  border-color: #f3dcd8;
  color: #e54d42;
}

.kpi-total .kpi-icon,
.kpi-passed .kpi-icon,
.kpi-returned .kpi-icon {
  background: rgb(255 255 255 / 72%);
  box-shadow: 0 8px 16px -12px currentColor;
}

.kpi-total .kpi-value,
.kpi-passed .kpi-value,
.kpi-returned .kpi-value {
  margin-top: 4px;
  font-size: 35px;
  letter-spacing: -0.6px;
}

.kpi-total .kpi-value {
  color: #2449c9;
}

.kpi-passed .kpi-value {
  color: #078352;
}

.kpi-returned .kpi-value {
  color: #c83b32;
}

.kpi-total .kpi-label,
.kpi-passed .kpi-label,
.kpi-returned .kpi-label {
  color: var(--ink-2);
  font-weight: 600;
}

.kpi-total .kpi-label {
  color: #2c4fae;
}

.kpi-passed .kpi-label {
  color: #0b7250;
}

.kpi-returned .kpi-label {
  color: #a24640;
}

.kpi-total .kpi-foot,
.kpi-passed .kpi-foot,
.kpi-returned .kpi-foot {
  color: #738096;
}

.kpi.compare {
  overflow: hidden;
  padding: 18px 19px;
  border-color: rgb(255 255 255 / 10%);
  background:
    radial-gradient(170px 120px at 100% 0%, rgb(134 164 255 / 28%), transparent 72%),
    linear-gradient(145deg, #172966 0%, #2548b4 58%, #3260d5 100%);
  color: #fff;
  box-shadow: 0 18px 34px -24px rgb(21 47 122 / 68%);
}

.kpi.compare::after {
  color: #fff;
  opacity: 0.13;
}

.compare .kpi-label {
  color: rgb(235 240 255 / 82%);
  font-weight: 600;
}

.compare .kpi-tag {
  border: 1px solid rgb(255 255 255 / 14%);
  background: rgb(255 255 255 / 10%);
  color: rgb(255 255 255 / 78%);
}

.compare-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  grid-template-areas:
    "meta value"
    "track track";
  align-items: center;
  gap: 5px 9px;
  width: 100%;
}

.compare-meta {
  grid-area: meta;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-width: 0;
}

.compare-row .compare-meta span {
  width: auto;
  color: rgb(238 242 255 / 78%);
  font-size: 11px;
}

.compare-row .compare-meta em {
  color: rgb(229 235 255 / 48%);
  font-size: 9px;
}

.compare-row b {
  grid-area: value;
  color: #9ef1cb;
  font-size: 18px;
  line-height: 1;
}

.compare-row.risk b {
  color: #ffb9b3;
}

.compare-row .compare-track {
  grid-area: track;
  display: block;
  width: 100%;
  height: 4px;
  overflow: hidden;
  border-radius: 999px;
  background: rgb(255 255 255 / 12%);
}

.compare-track i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #58dca3, #a5f3cf);
  box-shadow: 0 0 10px rgb(105 231 177 / 48%);
  transition: width 0.45s var(--ease);
}

.compare-row.risk .compare-track i {
  background: linear-gradient(90deg, #f27166, #ffb6b0);
  box-shadow: 0 0 10px rgb(249 120 109 / 40%);
}

.missing-card {
  position: relative;
  overflow: hidden;
  padding: 18px 20px 20px;
  border-color: #dfe6f1;
  background:
    radial-gradient(280px 140px at 100% 0%, rgb(255 184 84 / 10%), transparent 72%),
    linear-gradient(145deg, #fff 0%, #fbfcff 100%);
  box-shadow: 0 12px 30px -30px rgb(20 43 105 / 36%);
}

.missing-head {
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 15px;
}

.missing-kicker {
  display: block;
  margin-bottom: 2px;
  color: #a06a27;
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 1.1px;
}

.missing-head h2 {
  font-size: 16px;
  letter-spacing: -0.1px;
}

.missing-sub {
  padding-bottom: 2px;
}

.missing-list {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.missing-item {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 0;
  padding: 12px;
  border: 1px solid #ebe9e5;
  border-radius: 13px;
  background: rgb(255 255 255 / 82%);
  box-shadow: 0 8px 18px -20px rgb(76 57 28 / 36%);
  transition:
    transform 0.18s var(--ease),
    border-color 0.18s ease,
    box-shadow 0.18s ease;
}

.missing-item:hover {
  transform: translateY(-2px);
  border-color: #ead8bd;
  box-shadow: 0 12px 22px -20px rgb(76 57 28 / 42%);
}

.missing-rank {
  width: 32px;
  height: 32px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: linear-gradient(145deg, #fff2dc, #ffe5bd);
  color: #b56813;
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
}

.missing-content {
  flex: 1;
  min-width: 0;
}

.missing-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 7px;
}

.missing-row b {
  min-width: 0;
  overflow: hidden;
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 650;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.missing-row span {
  flex: none;
  color: #9c5c12;
  font-size: 10px;
  font-weight: 650;
  font-variant-numeric: tabular-nums;
}

.missing-track {
  display: block;
  width: 100%;
  height: 4px;
  overflow: hidden;
  border-radius: 999px;
  background: #f3eee6;
}

.missing-track i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #f7a72f, #ffd173);
  transition: width 0.45s var(--ease);
}

.missing-empty {
  display: block;
  padding: 8px 0 4px;
}

.table-card {
  border-color: #dde5f1;
  box-shadow: 0 14px 36px -34px rgb(20 43 105 / 42%);
}

.toolbar-title h2 {
  letter-spacing: -0.1px;
}

.table th {
  background: linear-gradient(180deg, #f9faff 0%, #f4f7fc 100%);
}

@media (max-width: 960px) {
  .checks-page .page-head {
    min-height: auto;
    padding: 23px 22px;
    border-radius: 20px;
  }

  .missing-list {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 820px) {
  .checks-page .page-head {
    flex-direction: column;
    align-items: stretch;
    gap: 17px;
    padding: 21px 18px;
    border-radius: 18px;
  }

  .checks-page .page-head h1 {
    font-size: 24px;
  }

  .checks-page .head-actions {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }

  .checks-page .pending-pill,
  .checks-page .head-refresh {
    height: 34px;
  }

  .checks-page .head-refresh {
    width: auto;
    padding: 0 12px;
    font-size: 11px;
  }
}

@media (max-width: 560px) {
  .checks-page .page-head .sub {
    max-width: none;
  }

  .head-meta {
    gap: 8px 12px;
    margin-top: 12px;
    font-size: 9px;
  }

  .kpi {
    min-height: 132px;
    padding: 14px;
  }

  .kpi-total .kpi-value,
  .kpi-passed .kpi-value,
  .kpi-returned .kpi-value {
    font-size: 30px;
  }

  .kpi.compare {
    padding: 15px 14px;
  }

  .missing-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 3px;
  }

  .missing-item {
    padding: 11px;
  }
}
</style>
