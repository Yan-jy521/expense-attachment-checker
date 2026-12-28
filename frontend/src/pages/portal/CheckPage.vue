<template>
  <div class="check-page">
    <header class="top">
      <div class="top-row">
        <RouterLink :to="`/p/${token}`" class="back">
          <span aria-hidden="true">‹</span>
          返回
        </RouterLink>
        <span class="step-label">第 3 步 · 核对材料</span>
      </div>
      <p class="eyebrow">报销材料自查</p>
      <h1>材料清单</h1>

      <div v-if="detail" class="summary">
        <span class="badge" :class="detail.status">{{ checkStatusText(detail.status) }}</span>
        <span class="amount">¥{{ centsToYuan(detail.amount_cents) }}</span>
        <span class="progress-text">{{ satisfiedCount }}/{{ totalCount }} 项齐全</span>
        <span class="progress-caption">当前自查进度</span>
        <div class="progress">
          <span class="progress-fill" :style="{ width: progressPercent + '%' }" />
        </div>
      </div>
      <p v-if="detail" class="owner">
        {{ detail.employee_name || "未填姓名" }}<i v-if="detail.dept"> · {{ detail.dept }}</i>
      </p>
    </header>

    <div v-if="loading" class="state">加载中…</div>
    <div v-else-if="loadError" class="state error">{{ loadError }}</div>

    <main v-else-if="detail" class="body">
      <div class="list-head">
        <div>
          <h2>按实际附件核对</h2>
          <p>份数按附在报销单里的材料填写，不确定时可稍后补充。</p>
        </div>
        <span>{{ progressPercent }}%</span>
      </div>

      <ul class="list">
        <li
          v-for="item in detail.items"
          :key="item.attach_key"
          class="item"
          :class="{ complete: (counts[item.attach_key] ?? 0) >= (item.required ?? item.min_count) }"
        >
          <div class="item-head">
            <span class="item-title">
              <i class="item-state" aria-hidden="true">
                {{ (counts[item.attach_key] ?? 0) >= (item.required ?? item.min_count) ? "✓" : "" }}
              </i>
              <span class="name">{{ item.attach_name }}</span>
            </span>
            <span
              class="count"
              :class="{ done: (counts[item.attach_key] ?? 0) >= (item.required ?? item.min_count) }"
            >
              {{ counts[item.attach_key] ?? 0 }}/{{ item.required ?? item.min_count }}
            </span>
          </div>

          <div class="item-body">
            <span class="count-label">已附</span>
            <div class="stepper">
              <button
                class="step"
                :data-minus="item.attach_key"
                :aria-label="`减少${item.attach_name}份数`"
                @click="bump(item.attach_key, -1)"
              >
                −
              </button>
              <button
                class="step add"
                :data-plus="item.attach_key"
                :aria-label="`增加${item.attach_name}份数`"
                @click="bump(item.attach_key, 1)"
              >
                ＋
              </button>
            </div>
            <label v-if="item.require_upload" class="upload">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M4 8.5h3l1.4-2h7.2l1.4 2h3v9H4z" />
                <circle cx="12" cy="13" r="3" />
              </svg>
              {{ uploadingKey === item.attach_key ? "上传中…" : "上传照片" }}
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp,application/pdf"
                :data-upload="item.attach_key"
                :disabled="uploadingKey === item.attach_key"
                @change="upload(item.attach_key, $event)"
              />
            </label>
            <span v-if="item.allow_later" class="tag">可稍后补</span>
          </div>

          <div v-if="thumbs[item.attach_key]?.length" class="thumbs">
            <a
              v-for="(thumb, i) in thumbs[item.attach_key]"
              :key="i"
              :href="thumb.file"
              target="_blank"
              rel="noopener"
              class="thumb-link"
              :title="`查看「${item.attach_name}」原图`"
            >
              <img :src="thumb.thumb" :alt="item.attach_name" />
            </a>
            <span class="thumb-hint">点击缩略图查看原图</span>
          </div>
          <div v-if="invoices[item.attach_key]?.length" class="invoices">
            <p v-for="(inv, i) in invoices[item.attach_key]" :key="i" class="invoice">
              <span aria-hidden="true">✓</span>
              发票号 {{ inv.no }}
              <span v-if="inv.amount"> · {{ centsToYuan(inv.amount) }} 元</span>
            </p>
          </div>
          <p v-if="item.note" class="note">{{ item.note }}</p>
        </li>
      </ul>

      <p v-if="error" class="error">{{ error }}</p>

      <section v-if="result" class="result">
        <div v-if="result.status === 'passed'" class="passed">
          <span class="passed-icon">✓</span>
          <div>
            <p class="passed-title">材料齐全</p>
            <p class="passed-sub">可以附上凭条提交报销了。</p>
          </div>
          <RouterLink v-if="result.ticket_no" :to="`/t/${result.ticket_no}`" class="ticket-link">
            查看凭条（{{ result.ticket_no }}）
          </RouterLink>
        </div>

        <div v-else class="missing">
          <div class="missing-head">
            <span>!</span>
            <p class="missing-title">还缺 {{ result.missing.length }} 项材料</p>
          </div>
          <ul>
            <li v-for="m in result.missing" :key="m.attach_key">
              <span>{{ m.attach_name }}</span>
              <span class="missing-count">{{ m.present }}/{{ m.required }}</span>
            </li>
          </ul>
        </div>

        <p v-for="w in result.warnings" :key="w.code" class="warning">⚠ {{ w.message }}</p>
      </section>
    </main>

    <div v-if="detail" class="bar">
      <div class="bar-copy">
        <b>{{ satisfiedCount === totalCount ? "清单已齐" : "检查一下再提交" }}</b>
        <span>{{ satisfiedCount }}/{{ totalCount }} 项已满足</span>
      </div>
      <button type="button" class="btn btn-primary" data-field="evaluate" :disabled="busy" @click="saveAndEvaluate">
        {{ busy ? "正在检查…" : "保存并检查材料" }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useRoute } from "vue-router";
import { showToast } from "vant";
import { api } from "../../api/client";
import type { CheckDetail, EvaluateResult, UploadedAttachment } from "../../api/types";
import { centsToYuan, checkStatusText } from "../../lib/format";

const props = defineProps<{ token: string; id: string }>();
const route = useRoute();
const access = computed(() => String(route.query.access ?? ""));

function withAccess(url: string): string {
  if (!access.value || url.includes("access=")) return url;
  const sep = url.includes("?") ? "&" : "?";
  return `${url}${sep}access=${encodeURIComponent(access.value)}`;
}

const detail = ref<CheckDetail | null>(null);
const counts = reactive<Record<string, number>>({});
const thumbs = reactive<Record<string, { thumb: string; file: string }[]>>({});
const invoices = reactive<Record<string, { no: string; amount: number | null }[]>>({});
const result = ref<EvaluateResult | null>(null);
const loading = ref(true);
const loadError = ref("");
const error = ref("");
const busy = ref(false);
const uploadingKey = ref("");

const totalCount = computed(() => detail.value?.items.length ?? 0);
const satisfiedCount = computed(() => {
  if (!detail.value) return 0;
  return detail.value.items.filter((item) => {
    const required = item.required ?? item.min_count;
    return (counts[item.attach_key] ?? 0) >= required;
  }).length;
});
const progressPercent = computed(() => {
  if (!totalCount.value) return 0;
  return Math.round((satisfiedCount.value / totalCount.value) * 100);
});

function addInvoice(key: string, no: string | null | undefined, cents: number | null | undefined): void {
  if (!no) return;
  (invoices[key] ??= []).push({ no, amount: cents ?? null });
}

function addThumb(key: string, thumb: string, file: string): void {
  (thumbs[key] ??= []).push({ thumb, file });
}

async function load(): Promise<void> {
  loading.value = true;
  loadError.value = "";
  try {
    const data = await api.get<CheckDetail>(withAccess(`/api/checks/${props.id}`));
    detail.value = data;
    for (const item of data.items) {
      counts[item.attach_key] = item.present_count;
    }
    for (const a of data.attachments ?? []) {
      const thumb = withAccess(a.thumb_url ?? "");
      addThumb(a.attach_key, thumb, withAccess(a.file_url ?? a.thumb_url ?? ""));
      addInvoice(a.attach_key, a.invoice_no, a.invoice_amount_cents);
    }
  } catch (err) {
    loadError.value = err instanceof Error ? err.message : "加载失败";
  } finally {
    loading.value = false;
  }
}

function bump(key: string, delta: number): void {
  const current = counts[key] ?? 0;
  counts[key] = Math.max(0, Math.min(99, current + delta));
  error.value = "";
}

function itemsPayload() {
  return (detail.value?.items ?? []).map((item) => ({
    expense_type_id: item.expense_type_id,
    attach_key: item.attach_key,
    present_count: counts[item.attach_key] ?? 0,
  }));
}

async function saveItems(): Promise<void> {
  await api.post(withAccess(`/api/checks/${props.id}/items`), { items: itemsPayload() });
}

async function saveAndEvaluate(): Promise<void> {
  error.value = "";
  busy.value = true;
  try {
    await saveItems();
    result.value = await api.post<EvaluateResult>(withAccess(`/api/checks/${props.id}/evaluate`));
  } catch (err) {
    error.value = err instanceof Error ? err.message : "保存失败";
  } finally {
    busy.value = false;
  }
}

async function upload(key: string, event: Event): Promise<void> {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) {
    return;
  }
  error.value = "";
  uploadingKey.value = key;
  try {
    const saved = await api.upload<UploadedAttachment>(
      withAccess(`/api/checks/${props.id}/attachments?attach_key=${encodeURIComponent(key)}`),
      file,
      { attach_key: key },
    );
    addThumb(
      key,
      withAccess(saved.thumb_url),
      withAccess(saved.file_url ?? saved.thumb_url),
    );
    addInvoice(key, saved.invoice_no, saved.invoice_amount_cents);
    if (saved.ocr_status === "ok" && saved.invoice_no) {
      showToast("已识别：发票号 " + saved.invoice_no);
    } else if (saved.ocr_status !== "ok") {
      showToast("照片已保存，未识别出发票信息");
    }
    counts[key] = Math.min(99, (counts[key] ?? 0) + 1);
    await saveItems();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "上传失败";
  } finally {
    uploadingKey.value = "";
    input.value = "";
  }
}

onMounted(load);
</script>

<style scoped>
.check-page {
  max-width: 560px;
  margin: 0 auto;
  min-height: 100vh;
  background: var(--surface-2);
  padding-bottom: 96px;
}

.top {
  background: linear-gradient(150deg, #1b3aa8 0%, #2f5bea 55%, #4f7bff 100%);
  color: #fff;
  padding: 16px 16px 18px;
  border-radius: 0 0 20px 20px;
  position: sticky;
  top: 0;
  z-index: 10;
}

.top-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.back {
  color: rgb(255 255 255 / 78%);
  text-decoration: none;
  font-size: 13px;
}

.top h1 {
  margin: 0;
  font-size: 18px;
  font-weight: 650;
}

.summary {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 12px;
  flex-wrap: wrap;
}

.badge {
  font-size: 11px;
  padding: 3px 9px;
  border-radius: 999px;
  background: rgb(255 255 255 / 22%);
  color: #fff;
}

.badge.passed {
  background: #12b76a;
}

.badge.returned {
  background: #f04438;
}

.amount {
  font-size: 20px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  letter-spacing: 0.3px;
}

.progress-text {
  margin-left: auto;
  font-size: 12px;
  color: rgb(255 255 255 / 85%);
  font-variant-numeric: tabular-nums;
}

.progress {
  width: 100%;
  height: 5px;
  background: rgb(255 255 255 / 25%);
  border-radius: 999px;
  overflow: hidden;
  margin-top: 2px;
}

.progress-fill {
  display: block;
  height: 100%;
  background: #9be7c4;
  border-radius: 999px;
  transition: width 0.25s ease;
}

.owner {
  margin: 10px 0 0;
  font-size: 12px;
  color: rgb(255 255 255 / 80%);
}

.owner i {
  font-style: normal;
}

.body {
  padding: 14px 14px 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.item {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  padding: 14px;
}

.item-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.name {
  font-size: 15px;
  font-weight: 600;
  color: var(--ink);
}

.count {
  font-size: 14px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--warn);
  background: var(--warn-bg);
  border-radius: 999px;
  padding: 2px 9px;
}

.count.done {
  color: #067647;
  background: var(--success-bg);
}

.item-body {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
}

.stepper {
  display: flex;
  gap: 8px;
}

.step {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--surface);
  font-size: 16px;
  line-height: 1;
  color: var(--ink);
  cursor: pointer;
}

.step:active {
  background: var(--brand-050);
  border-color: var(--brand);
  color: var(--brand);
}

.upload {
  margin-left: auto;
  color: var(--brand);
  font-size: 13px;
  cursor: pointer;
  border: 1px dashed #c7d5ff;
  background: var(--brand-050);
  border-radius: 999px;
  padding: 6px 12px;
  white-space: nowrap;
}

.upload input {
  display: none;
}

.tag {
  font-size: 11px;
  color: var(--ink-3);
  background: var(--surface-2);
  border-radius: 999px;
  padding: 3px 8px;
  white-space: nowrap;
}

.thumbs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 10px;
}

.thumbs img {
  width: 56px;
  height: 56px;
  object-fit: cover;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: var(--surface-2);
}

.thumb-link {
  display: block;
  line-height: 0;
  border-radius: 8px;
  overflow: hidden;
}

.thumb-link:active {
  opacity: 0.8;
}

.invoices {
  margin: 6px 0 0;
}

.invoice {
  margin: 2px 0;
  font-size: 12px;
  color: var(--ink-3);
}

.note {
  margin: 8px 0 0;
  font-size: 12px;
  color: var(--ink-3);
}

.state {
  padding: 40px 16px;
  text-align: center;
  color: var(--ink-3);
}

.error {
  color: var(--danger);
  font-size: 13px;
  margin: 0;
  padding: 0 2px;
}

.result {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.passed {
  background: var(--success-bg);
  border: 1px solid #b5e8cd;
  border-radius: var(--radius);
  padding: 16px;
  text-align: center;
}

.passed-icon {
  display: inline-grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #12b76a;
  color: #fff;
  font-size: 18px;
  margin-bottom: 6px;
}

.passed-title {
  margin: 0;
  font-size: 16px;
  font-weight: 650;
  color: #067647;
}

.passed-sub {
  margin: 4px 0 12px;
  font-size: 13px;
  color: #067647;
}

.ticket-link {
  display: inline-block;
  background: #12b76a;
  color: #fff;
  text-decoration: none;
  border-radius: 999px;
  padding: 9px 18px;
  font-size: 13px;
  font-weight: 600;
}

.missing {
  background: var(--warn-bg);
  border: 1px solid #fde7c3;
  border-radius: var(--radius);
  padding: 14px 16px;
}

.missing-title {
  margin: 0 0 8px;
  font-size: 14px;
  font-weight: 650;
  color: #b54708;
}

.missing ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
  color: #7a4407;
}

.missing li {
  display: flex;
  justify-content: space-between;
}

.missing-count {
  font-variant-numeric: tabular-nums;
}

.warning {
  margin: 0;
  background: var(--warn-bg);
  border: 1px solid #fde7c3;
  border-radius: var(--radius-sm);
  padding: 10px 12px;
  font-size: 12px;
  color: #b54708;
}

.bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  max-width: 560px;
  margin: 0 auto;
  padding: 12px 14px calc(12px + env(safe-area-inset-bottom));
  background: rgb(255 255 255 / 92%);
  backdrop-filter: blur(8px);
  border-top: 1px solid var(--line);
  z-index: 20;
}

.bar .btn {
  width: 100%;
  height: 46px;
  font-size: 15px;
}

/* Refined self-check layout */
.check-page {
  max-width: 720px;
  background:
    linear-gradient(180deg, #eef3ff 0, transparent 310px),
    var(--surface-2);
  box-shadow: 0 0 60px -42px rgb(16 24 40 / 45%);
}

.top {
  overflow: hidden;
  padding: 17px 20px 20px;
  border-radius: 0 0 28px 28px;
  background:
    radial-gradient(330px 220px at 88% 0%, rgb(255 255 255 / 16%) 0%, transparent 65%),
    linear-gradient(145deg, #18399e 0%, #2f5bea 54%, #6288ff 100%);
  box-shadow: 0 12px 26px -24px rgb(24 57 158 / 65%);
}

.top::after {
  content: "";
  position: absolute;
  width: 160px;
  height: 160px;
  right: -88px;
  bottom: -100px;
  border: 1px solid rgb(255 255 255 / 14%);
  border-radius: 50%;
  box-shadow: 0 0 0 28px rgb(255 255 255 / 4%);
  pointer-events: none;
}

.top-row {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.back {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.back span {
  font-size: 20px;
  line-height: 1;
  transform: translateY(-1px);
}

.step-label {
  color: rgb(255 255 255 / 52%);
  font-size: 10px;
  letter-spacing: 0.4px;
}

.eyebrow {
  position: relative;
  z-index: 1;
  margin: 22px 0 3px;
  color: rgb(255 255 255 / 55%);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 1.5px;
}

.top h1 {
  position: relative;
  z-index: 1;
  margin: 0;
  font-size: 26px;
  line-height: 1.25;
  font-weight: 700;
  letter-spacing: -0.4px;
}

.summary {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  gap: 8px 10px;
  margin-top: 17px;
}

.summary .badge {
  height: 23px;
  padding: 0 9px;
  border: 1px solid rgb(255 255 255 / 18%);
  font-size: 10px;
}

.summary .badge::before {
  width: 5px;
  height: 5px;
}

.amount {
  font-size: 22px;
  letter-spacing: -0.2px;
}

.progress-text {
  padding: 3px 9px;
  border-radius: 999px;
  background: rgb(255 255 255 / 11%);
  color: #fff;
  font-size: 10px;
}

.progress-caption {
  grid-column: 1 / 3;
  color: rgb(255 255 255 / 54%);
  font-size: 9px;
  letter-spacing: 0.4px;
}

.progress {
  grid-column: 1 / -1;
  height: 6px;
  margin-top: 0;
  background: rgb(255 255 255 / 17%);
}

.progress-fill {
  background: linear-gradient(90deg, #8af0bf, #d8ffe9);
  box-shadow: 0 0 14px rgb(138 240 191 / 35%);
}

.owner {
  position: relative;
  z-index: 1;
  margin-top: 10px;
  color: rgb(255 255 255 / 62%);
}

.body {
  gap: 11px;
  padding: 16px 16px 0;
}

.list-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 14px;
  padding: 1px 2px 4px;
}

.list-head h2 {
  margin: 0;
  color: var(--ink);
  font-size: 15px;
  font-weight: 650;
  letter-spacing: 0.1px;
}

.list-head p {
  margin: 3px 0 0;
  color: var(--ink-3);
  font-size: 10px;
}

.list-head > span {
  color: var(--brand);
  font-size: 12px;
  font-weight: 650;
  font-variant-numeric: tabular-nums;
}

.list {
  gap: 10px;
}

.item {
  position: relative;
  overflow: hidden;
  padding: 15px 16px;
  border-color: #e5e9ef;
  box-shadow: 0 7px 22px -22px rgb(16 24 40 / 42%);
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.item.complete {
  border-color: #d5ebdf;
  box-shadow: 0 8px 24px -24px rgb(6 118 71 / 42%);
}

.item.complete::before {
  content: "";
  position: absolute;
  top: 16px;
  bottom: 16px;
  left: 0;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--success);
}

.item-head {
  align-items: center;
}

.item-title {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}

.item-state {
  width: 21px;
  height: 21px;
  flex: none;
  border: 1px solid #dce2ea;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--surface-2);
  color: #fff;
  font-size: 10px;
  font-style: normal;
  font-weight: 800;
}

.item.complete .item-state {
  border-color: var(--success);
  background: var(--success);
}

.name {
  font-size: 14px;
  font-weight: 650;
}

.count {
  padding: 3px 10px;
  font-size: 12px;
}

.item-body {
  flex-wrap: wrap;
  margin-top: 12px;
  gap: 7px;
}

.count-label {
  margin-right: -2px;
  color: var(--ink-3);
  font-size: 10px;
}

.stepper {
  gap: 6px;
}

.step {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: var(--surface-2);
  color: var(--ink-2);
  font-size: 17px;
  transition:
    border-color 0.15s ease,
    background 0.15s ease,
    color 0.15s ease,
    transform 0.15s ease;
}

.step:hover {
  border-color: #c6d3f7;
  background: var(--brand-050);
  color: var(--brand);
}

.step:active {
  transform: scale(0.94);
}

.step.add {
  border-color: #d4defb;
  background: var(--brand-050);
  color: var(--brand);
}

.upload {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 32px;
  margin-left: auto;
  padding: 6px 11px;
  border-radius: 9px;
  font-size: 12px;
  font-weight: 550;
  transition:
    background 0.15s ease,
    border-color 0.15s ease;
}

.upload svg {
  width: 15px;
  height: 15px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.upload:hover {
  border-color: #aebff5;
  background: #e8eeff;
}

.tag {
  padding: 4px 8px;
  border: 1px solid var(--line-soft);
  background: #fff;
  color: var(--ink-3);
  font-size: 10px;
}

.thumbs {
  align-items: center;
  gap: 7px;
  margin-top: 12px;
  padding: 8px;
  border-radius: 11px;
  background: var(--surface-2);
}

.thumbs img {
  width: 54px;
  height: 54px;
  border-radius: 9px;
}

.thumb-hint {
  color: var(--ink-3);
  font-size: 9px;
}

.invoices {
  margin-top: 7px;
}

.invoice {
  display: flex;
  align-items: center;
  gap: 5px;
  margin: 2px 0;
  color: var(--ink-2);
  font-size: 10px;
}

.invoice > span {
  color: var(--success);
  font-weight: 800;
}

.note {
  margin-top: 9px;
  padding: 7px 9px;
  border-radius: 8px;
  background: var(--surface-2);
  line-height: 1.5;
}

.error {
  padding: 10px 12px;
  border: 1px solid #f7d3cf;
  border-radius: var(--radius-sm);
  background: var(--danger-bg);
}

.result {
  gap: 9px;
  margin-top: 2px;
}

.passed {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 15px 16px;
  text-align: left;
  background: linear-gradient(135deg, #ecfdf3 0%, #f8fffb 100%);
}

.passed-icon {
  flex: none;
  width: 38px;
  height: 38px;
  margin: 0;
  box-shadow: 0 6px 14px -8px rgb(18 183 106 / 65%);
}

.passed > div {
  min-width: 0;
}

.passed-title {
  font-size: 15px;
}

.passed-sub {
  margin: 2px 0 0;
  font-size: 11px;
}

.ticket-link {
  flex: none;
  margin-left: auto;
  padding: 9px 13px;
  border-radius: 9px;
  font-size: 11px;
  box-shadow: 0 7px 15px -9px rgb(18 183 106 / 70%);
}

.missing {
  border-radius: var(--radius);
  background: linear-gradient(135deg, #fffaeb 0%, #fffdf7 100%);
}

.missing-head {
  display: flex;
  align-items: center;
  gap: 8px;
}

.missing-head > span {
  width: 20px;
  height: 20px;
  flex: none;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--warn);
  color: #fff;
  font-size: 11px;
  font-weight: 800;
}

.missing-title {
  margin: 0;
  font-size: 13px;
}

.missing ul {
  margin-top: 9px;
  padding-top: 8px;
  border-top: 1px solid #f5e5c4;
}

.warning {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  line-height: 1.55;
}

.bar {
  max-width: 720px;
  display: flex;
  align-items: center;
  gap: 14px;
  box-shadow: 0 -8px 20px -20px rgb(16 24 40 / 45%);
}

.bar-copy {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.bar-copy b {
  color: var(--ink);
  font-size: 11px;
  font-weight: 650;
}

.bar-copy span {
  color: var(--ink-3);
  font-size: 9px;
  font-variant-numeric: tabular-nums;
}

.bar .btn {
  width: auto;
  min-width: 210px;
}

@media (max-width: 520px) {
  .top {
    padding-right: 17px;
    padding-left: 17px;
  }

  .body {
    padding-right: 13px;
    padding-left: 13px;
  }

  .summary {
    grid-template-columns: auto minmax(0, 1fr) auto;
  }

  .amount {
    font-size: 20px;
  }

  .list-head p {
    max-width: 290px;
    line-height: 1.5;
  }

  .item {
    padding: 14px;
  }

  .upload {
    padding-right: 9px;
    padding-left: 9px;
  }

  .thumb-hint {
    display: none;
  }

  .passed {
    flex-wrap: wrap;
  }

  .passed > div {
    flex: 1;
  }

  .ticket-link {
    width: 100%;
    margin-left: 0;
    text-align: center;
  }

  .bar-copy {
    display: none;
  }

  .bar .btn {
    width: 100%;
  }
}
</style>
