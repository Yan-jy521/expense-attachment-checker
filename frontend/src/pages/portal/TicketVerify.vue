<template>
  <div class="ticket-page">
    <div class="ticket-topbar">
      <RouterLink to="/" class="brand">
        <span class="brand-mark">材</span>
        <span><b>材料齐</b><small>报销附件自查</small></span>
      </RouterLink>
      <span class="verified-tag"><i />核验页</span>
      <div v-if="ticket" class="top-actions">
        <button type="button" class="top-action" @click="copyLink">
          {{ copied ? "已复制" : "复制核验链接" }}
        </button>
        <button type="button" class="top-action primary" @click="printTicket">打印 / 保存</button>
      </div>
    </div>

    <div v-if="loading" class="state">加载中…</div>
    <div v-else-if="error" class="state">
      <span class="state-icon">!</span>
      <p class="error">{{ error }}</p>
      <RouterLink to="/" class="link">返回首页</RouterLink>
    </div>

    <article v-else-if="ticket" class="paper">
      <header class="head">
        <span class="verified-mark">✓ 已完成自查</span>
        <p class="label">报销材料自查凭条</p>
        <h1>{{ ticket.company }}</h1>
        <p class="no">NO. {{ ticket.ticket_no }}</p>
      </header>

      <div class="amount-block">
        <span class="currency">¥</span>
        <b class="amount">{{ centsToYuan(ticket.amount_cents) }}</b>
        <span class="unit">元</span>
      </div>

      <dl class="meta">
        <div>
          <dt>经办人</dt>
          <dd>{{ ticket.employee || "—" }}<span v-if="ticket.dept"> · {{ ticket.dept }}</span></dd>
        </div>
        <div>
          <dt>费用类型</dt>
          <dd>{{ ticket.expense_type_name || "—" }}</dd>
        </div>
        <div v-if="ticket.note">
          <dt>事由</dt>
          <dd>{{ ticket.note }}</dd>
        </div>
        <div>
          <dt>生成时间</dt>
          <dd>{{ formatTime(ticket.created_at) }}</dd>
        </div>
        <div v-if="ticket.verify_code">
          <dt>校验码</dt>
          <dd class="verify">{{ ticket.verify_code }}</dd>
        </div>
      </dl>

      <section class="items">
        <p class="section-title">材料明细</p>
        <ul>
          <li v-for="item in ticket.items" :key="item.attach_key">
            <span class="check">✓</span>
            <span class="item-name">{{ item.attach_name }}</span>
            <span class="item-count">{{ item.present_count }}/{{ item.required ?? item.min_count }}</span>
          </li>
        </ul>
      </section>

      <section v-if="ticket.warnings.length" class="warnings">
        <p class="section-title">需说明事项</p>
        <p v-for="w in ticket.warnings" :key="w.code">• {{ w.message }}</p>
      </section>

      <section v-if="ticket.exceptions.length" class="exceptions">
        <p class="section-title">例外说明</p>
        <p v-for="e in ticket.exceptions" :key="e.attach_key">{{ e.attach_name }}：{{ e.reason }}</p>
      </section>

      <footer class="foot">
        <div class="foot-text">
          <p class="done">材料已按公司要求自查齐全，可直接附在报销单后提交。</p>
          <p v-if="ticket.verify_code" class="code">校验码 {{ ticket.verify_code }} · 财务可按票号在系统中核验</p>
          <p class="hint">截图本页即可作为收件凭证</p>
        </div>
        <div v-if="ticket.verify_code" class="stamp">
          <span class="stamp-top">自查</span>
          <span class="stamp-code">{{ ticket.verify_code }}</span>
          <span class="stamp-bottom">已核验</span>
        </div>
      </footer>
    </article>

    <p v-if="ticket" class="screen-hint">截图本页即可作为收件凭证，也可以通过上方按钮打印或保存为 PDF。</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { api } from "../../api/client";
import type { TicketSnapshot } from "../../api/types";
import { centsToYuan } from "../../lib/format";

const props = defineProps<{ ticketNo: string }>();

const ticket = ref<TicketSnapshot | null>(null);
const loading = ref(true);
const error = ref("");
const copied = ref(false);

function printTicket(): void {
  window.print();
}

async function copyLink(): Promise<void> {
  try {
    await navigator.clipboard.writeText(window.location.href);
    copied.value = true;
    window.setTimeout(() => {
      copied.value = false;
    }, 1800);
  } catch {
    copied.value = false;
  }
}

function formatTime(iso: string): string {
  if (!iso) {
    return "—";
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return iso;
  }
  return date.toLocaleString("zh-CN", {
    timeZone: "Asia/Shanghai",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

async function load(): Promise<void> {
  loading.value = true;
  error.value = "";
  try {
    ticket.value = await api.get<TicketSnapshot>(`/api/tickets/${props.ticketNo}`);
  } catch (err) {
    error.value = err instanceof Error ? err.message : "凭条加载失败";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<style scoped>
.ticket-page {
  max-width: 680px;
  margin: 0 auto;
  padding: 0 16px 40px;
  min-height: 100vh;
  background:
    linear-gradient(180deg, #eef3ff 0, transparent 260px),
    var(--surface-2);
  box-shadow: 0 0 60px -42px rgb(16 24 40 / 45%);
}

.ticket-topbar {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 68px;
  margin: 0 -16px 18px;
  padding: 0 20px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--ink);
  text-decoration: none;
}

.brand-mark {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: linear-gradient(135deg, var(--brand), #6f8ff0);
  color: #fff;
  font-size: 14px;
  font-weight: 750;
  box-shadow: 0 6px 15px -8px rgb(47 91 234 / 65%);
}

.brand > span:last-child {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.brand b {
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.2px;
}

.brand small {
  color: var(--ink-3);
  font-size: 9px;
}

.verified-tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 8px;
  border: 1px solid #d5ebdf;
  border-radius: 999px;
  background: var(--success-bg);
  color: #067647;
  font-size: 9px;
}

.verified-tag i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--success);
}

.top-actions {
  display: flex;
  gap: 7px;
  margin-left: auto;
}

.top-action {
  height: 32px;
  padding: 0 11px;
  border: 1px solid var(--line);
  border-radius: 9px;
  background: rgb(255 255 255 / 72%);
  color: var(--ink-2);
  font-size: 10px;
  cursor: pointer;
  transition:
    border-color 0.15s ease,
    color 0.15s ease,
    background 0.15s ease;
}

.top-action:hover {
  border-color: #c5d1ee;
  color: var(--ink);
}

.top-action.primary {
  border-color: var(--brand);
  background: var(--brand);
  color: #fff;
}

.top-action.primary:hover {
  background: var(--brand-600);
}

.paper {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 20px;
  box-shadow: 0 24px 50px -34px rgb(16 24 40 / 45%);
  padding: 26px 24px 20px;
  position: relative;
  overflow: hidden;
}

.paper::before {
  content: "";
  position: absolute;
  inset: 0 0 auto;
  height: 4px;
  background: linear-gradient(90deg, var(--brand), #7d9cff 62%, #9be7c4);
}

.head {
  text-align: center;
  padding-bottom: 16px;
  border-bottom: 1px dashed var(--line);
}

.verified-mark {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 10px;
  padding: 4px 9px;
  border-radius: 999px;
  background: var(--success-bg);
  color: #067647;
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.label {
  margin: 0 0 7px;
  font-size: 10px;
  letter-spacing: 2.5px;
  color: var(--ink-3);
}

.head h1 {
  margin: 0 0 6px;
  font-size: 21px;
  font-weight: 700;
  letter-spacing: -0.2px;
  color: var(--ink);
}

.no {
  margin: 0;
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--ink-2);
  letter-spacing: 1px;
}

.amount-block {
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: 4px;
  padding: 22px 0 8px;
}

.currency {
  font-size: 18px;
  color: var(--ink-2);
  font-weight: 600;
}

.amount {
  font-size: 43px;
  font-weight: 700;
  line-height: 1;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.5px;
}

.unit {
  font-size: 13px;
  color: var(--ink-3);
}

.meta {
  margin: 14px 0 4px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px 16px;
  font-size: 13px;
  padding: 15px;
  border-bottom: 1px dashed var(--line);
  border-radius: 11px;
  background: var(--surface-2);
}

.meta div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.meta dt {
  color: var(--ink-3);
  font-size: 11px;
}

.meta dd {
  margin: 0;
  color: var(--ink);
}

.verify {
  font-family: var(--font-mono);
  letter-spacing: 2px;
  color: var(--brand-600);
  font-weight: 600;
}

.section-title {
  margin: 18px 0 8px;
  font-size: 10px;
  letter-spacing: 1px;
  color: var(--ink-3);
  font-weight: 600;
}

.items ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

.items li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 0;
  font-size: 14px;
  border-bottom: 1px dashed var(--line-soft);
}

.items li:last-child {
  border-bottom: none;
}

.check {
  color: #12b76a;
  font-weight: 700;
}

.item-name {
  flex: 1;
}

.item-count {
  color: var(--ink-3);
  font-variant-numeric: tabular-nums;
  font-size: 12px;
}

.warnings p,
.exceptions p {
  margin: 4px 0;
  font-size: 12px;
  color: #b54708;
}

.foot {
  margin-top: 18px;
  padding-top: 15px;
  border-top: 1px dashed var(--line);
  display: flex;
  align-items: center;
  gap: 12px;
}

.foot-text {
  flex: 1;
  font-size: 11px;
  color: var(--ink-3);
}

.done {
  margin: 0 0 6px;
  color: var(--ink-2);
  font-size: 11px;
  line-height: 1.6;
}

.code {
  margin: 0 0 6px;
  color: var(--ink-2);
}

.hint {
  margin: 0;
  color: #b0b6c2;
}

.stamp {
  width: 78px;
  height: 78px;
  border: 2px solid #e5484d;
  border-radius: 50%;
  color: #e5484d;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  transform: rotate(-9deg);
  opacity: 0.9;
  flex: 0 0 auto;
  background: rgb(229 72 77 / 3%);
}

.stamp-top,
.stamp-bottom {
  font-size: 9px;
  letter-spacing: 1px;
}

.stamp-code {
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 1px;
}

.state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 90px 16px;
  text-align: center;
  color: var(--ink-3);
}

.state-icon {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--danger-bg);
  color: var(--danger);
  font-size: 18px;
  font-weight: 700;
}

.error {
  color: var(--danger);
  margin: 0;
}

.link {
  color: var(--brand);
}

.screen-hint {
  max-width: 460px;
  margin: 16px auto 0;
  padding: 0 18px;
  color: var(--ink-3);
  font-size: 10px;
  line-height: 1.6;
  text-align: center;
}

@media (max-width: 520px) {
  .ticket-page {
    padding-right: 12px;
    padding-left: 12px;
  }

  .ticket-topbar {
    min-height: 62px;
    margin-right: -12px;
    margin-left: -12px;
    padding: 0 14px;
  }

  .brand small,
  .verified-tag {
    display: none;
  }

  .top-action {
    padding: 0 9px;
    font-size: 9px;
  }

  .paper {
    padding: 24px 18px 18px;
    border-radius: 17px;
  }

  .amount {
    font-size: 37px;
  }

  .meta {
    gap: 10px 12px;
    padding: 13px;
  }

  .foot {
    align-items: flex-end;
  }
}

@media print {
  .ticket-page {
    max-width: none;
    padding: 0;
    background: #fff;
    box-shadow: none;
  }

  .ticket-topbar,
  .screen-hint {
    display: none !important;
  }

  .paper {
    border: none;
    border-radius: 0;
    box-shadow: none;
    padding: 12mm;
  }

  .top-actions {
    display: none;
  }
}
</style>
