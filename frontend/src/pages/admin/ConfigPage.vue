<template>
  <div class="config">
    <header class="page-head">
      <div class="head-copy">
        <span class="page-kicker">工作台 / 规则配置</span>
        <h1>规则配置</h1>
        <p class="sub">配置费用类型、材料清单与标准阈值；员工端会按这里的规则逐项检查</p>
        <div class="head-meta">
          <span><i />配置中心</span>
          <span>保存后自动同步到员工端</span>
        </div>
      </div>
      <div class="head-actions">
        <span class="live-pill"><i />配置实时生效</span>
        <a href="/admin/checks" class="btn">查看单据</a>
      </div>
    </header>

    <nav class="config-nav" aria-label="配置分区">
      <a href="#company">公司信息</a>
      <a href="#types">费用类型</a>
      <a href="#rules">材料规则</a>
      <a href="#standards">标准阈值</a>
      <a href="#portal">员工入口</a>
    </nav>

    <section class="config-overview" aria-label="配置概览">
      <div class="overview-card blue">
        <span class="overview-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="4" y="4" width="6" height="6" rx="1.6" />
            <rect x="14" y="4" width="6" height="6" rx="1.6" />
            <rect x="4" y="14" width="6" height="6" rx="1.6" />
            <rect x="14" y="14" width="6" height="6" rx="1.6" />
          </svg>
        </span>
        <div>
          <span class="overview-label">费用类型</span>
          <b>{{ types.length }}<em> 类</em></b>
          <small>已启用的报销分类</small>
        </div>
      </div>

      <div class="overview-card green">
        <span class="overview-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 4h12v16H6zM9 8h6M9 12h6M9 16h4" />
          </svg>
        </span>
        <div>
          <span class="overview-label">当前材料清单</span>
          <b>{{ rules.length }}<em> 项</em></b>
          <small>{{ selectedTypeName || "请选择费用类型" }}</small>
        </div>
      </div>

      <div class="overview-card indigo">
        <span class="overview-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M12 3 4.5 6.4v5.4c0 4.5 3.1 7.8 7.5 9.2 4.4-1.4 7.5-4.7 7.5-9.2V6.4L12 3Z" />
            <path d="m8.7 12.1 2.2 2.2 4.5-4.6" />
          </svg>
        </span>
        <div>
          <span class="overview-label">同步状态</span>
          <b class="status-value"><i />实时生效</b>
          <small>员工自查页读取最新规则</small>
        </div>
      </div>
    </section>

    <section id="company" class="card company-card">
      <div class="card-head">
        <span class="card-icon">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 20V7l8-3 8 3v13M8 10h2M14 10h2M8 14h2M14 14h2M10 20v-3h4v3" />
          </svg>
        </span>
        <h2>公司信息</h2>
        <span class="hint">显示在员工自查页与凭条上</span>
      </div>
      <div class="company-row">
        <input
          v-model="companyName"
          class="text company-input"
          data-field="company-name"
          maxlength="50"
          placeholder="输入公司名称"
        />
        <button
          type="button"
          class="btn btn-primary"
          data-field="save-company"
          :disabled="savingCompany"
          @click="saveCompany"
        >
          {{ savingCompany ? "保存中…" : "保存公司信息" }}
        </button>
        <span v-if="companyMessage" class="message-inline">{{ companyMessage }}</span>
      </div>
    </section>

    <section id="types" class="card">
      <div class="card-head">
        <span class="card-icon blue">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="4" y="4" width="6" height="6" rx="1.5" />
            <rect x="14" y="4" width="6" height="6" rx="1.5" />
            <rect x="4" y="14" width="6" height="6" rx="1.5" />
            <rect x="14" y="14" width="6" height="6" rx="1.5" />
          </svg>
        </span>
        <h2>费用类型</h2>
        <span class="hint">点选后编辑该类型的材料清单</span>
      </div>
      <div class="type-tabs">
        <button
          v-for="item in types"
          :key="item.id"
          type="button"
          class="type-tab"
          :class="{ active: item.id === selectedId }"
          :data-type="item.id"
          @click="selectType(item.id)"
        >
          {{ item.name }}
        </button>
      </div>
      <p v-if="!types.length" class="hint">还没有费用类型，请先在后台种子数据中初始化。</p>
    </section>

    <section v-if="selectedId" id="rules" class="card">
      <div class="card-head">
        <span class="card-icon green">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 4h12v16H6zM9 8h6M9 12h6M9 16h4" />
          </svg>
        </span>
        <h2>材料清单规则</h2>
        <span class="hint">最少份数为 0 表示按需</span>
      </div>
      <div class="table-wrap">
        <table class="rule-table">
          <thead>
            <tr>
              <th class="name-col">材料名称</th>
              <th class="num">最少份数</th>
              <th class="center">可稍后补</th>
              <th class="center">需上传</th>
              <th class="source-col">数量来源</th>
              <th class="ops">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(rule, index) in rules" :key="rule.attach_key">
              <td>
                <input v-model="rule.attach_name" class="text" />
              </td>
              <td class="num">
                <input
                  v-model.number="rule.min_count"
                  type="number"
                  min="0"
                  max="99"
                  class="num-input"
                  :data-field="`min_count-${rule.attach_key}`"
                />
              </td>
              <td class="center"><input v-model="rule.allow_later" type="checkbox" class="check" /></td>
              <td class="center"><input v-model="rule.require_upload" type="checkbox" class="check" /></td>
              <td class="source-col">
                <select v-model="rule.depends_on" class="select">
                  <option value="none">固定份数</option>
                  <option value="nights">按住宿晚数</option>
                  <option value="people">按人数</option>
                  <option value="days">按天数</option>
                </select>
              </td>
              <td class="ops">
                <button
                  type="button"
                  class="link-danger"
                  :data-delete="rule.attach_key"
                  @click="removeRule(index)"
                >
                  删除
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="row-actions">
        <button type="button" class="btn btn-ghost" data-field="add-rule" @click="addRule">
          ＋ 加一条规则
        </button>
        <button
          type="button"
          class="btn btn-primary"
          data-field="save-rules"
          :disabled="savingRules"
          @click="saveRules"
        >
          {{ savingRules ? "保存中…" : "保存规则" }}
        </button>
      </div>
      <p v-if="rulesMessage" class="message">{{ rulesMessage }}</p>
    </section>

    <section id="standards" class="card">
      <div class="card-head">
        <span class="card-icon orange">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M5 18h14M7 15l3-4 3 2 4-6" />
            <circle cx="7" cy="15" r="1" />
            <circle cx="10" cy="11" r="1" />
            <circle cx="13" cy="13" r="1" />
            <circle cx="17" cy="7" r="1" />
          </svg>
        </span>
        <h2>标准阈值</h2>
        <span class="hint">超限时在员工端提示，不阻断提交</span>
      </div>
      <div class="settings-grid">
        <label class="setting">
          <span>住宿上限（元/晚）</span>
          <input v-model="hotelYuan" data-field="hotel_limit" inputmode="decimal" />
        </label>
        <label class="setting">
          <span>餐费上限（元/人·天）</span>
          <input v-model="mealYuan" data-field="meal_limit" inputmode="decimal" />
        </label>
        <label class="setting">
          <span>招待上限（元/人）</span>
          <input v-model="entertainmentYuan" data-field="entertainment_limit" inputmode="decimal" />
        </label>
        <label class="setting checkbox">
          <input v-model="daysCheck" type="checkbox" />
          <span>校验住宿晚数不超过出差天数</span>
        </label>
      </div>
      <div class="row-actions end">
        <button
          type="button"
          class="btn btn-primary"
          data-field="save-settings"
          :disabled="savingSettings"
          @click="saveSettings"
        >
          {{ savingSettings ? "保存中…" : "保存阈值" }}
        </button>
      </div>
      <p v-if="settingsMessage" class="message">{{ settingsMessage }}</p>
    </section>

    <section id="portal" class="card portal-card">
      <div class="card-head">
        <span class="card-icon purple">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M10 13a4 4 0 0 0 5.7 0l2.4-2.4a4 4 0 1 0-5.7-5.7L11 6.3" />
            <path d="M14 11a4 4 0 0 0-5.7 0l-2.4 2.4a4 4 0 1 0 5.7 5.7l1.4-1.4" />
          </svg>
        </span>
        <h2>员工自查入口</h2>
        <span class="hint">把链接发到群里，员工点开即可自查</span>
      </div>
      <div class="portal">
        <div class="portal-field">
          <span>员工链接</span>
          <code class="portal-url">{{ portalUrl }}</code>
        </div>
        <button type="button" class="btn btn-ghost" data-field="copy-link" @click="copyLink">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="8" y="8" width="11" height="11" rx="2" />
            <path d="M16 8V5H5v11h3" />
          </svg>
          复制
        </button>
      </div>
      <p v-if="copyMessage" class="message">{{ copyMessage }}</p>
      <p class="hint">手机需与本机连同一个 Wi-Fi；此地址由本机局域网 IP 生成，换网络后请重新复制。</p>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { api } from "../../api/client";
import type { AttachmentRule, ExpenseType } from "../../api/types";

interface Settings {
  hotel_limit_cents: number;
  meal_limit_cents: number;
  entertainment_limit_cents: number;
  days_check_enabled: boolean;
  company_name?: string;
}

const types = ref<ExpenseType[]>([]);
const selectedId = ref<number | null>(null);
const rules = ref<AttachmentRule[]>([]);
const portalUrl = ref("");

const companyName = ref("");
const hotelYuan = ref("0");
const mealYuan = ref("0");
const entertainmentYuan = ref("0");
const daysCheck = ref(true);

const savingCompany = ref(false);
const savingRules = ref(false);
const savingSettings = ref(false);
const companyMessage = ref("");
const rulesMessage = ref("");
const settingsMessage = ref("");
const copyMessage = ref("");

const selectedTypeName = computed(
  () => types.value.find((item) => item.id === selectedId.value)?.name ?? "",
);

function centsToInput(cents: number): string {
  return String(cents / 100);
}

async function load(): Promise<void> {
  const [typeList, settings, link] = await Promise.all([
    api.get<ExpenseType[]>("/api/admin/expense-types"),
    api.get<Settings>("/api/admin/settings"),
    api.get<{ url: string; lan_url?: string }>("/api/admin/portal-link"),
  ]);
  types.value = typeList;
  portalUrl.value = link.lan_url || link.url;
  companyName.value = settings.company_name ?? "";
  hotelYuan.value = centsToInput(settings.hotel_limit_cents);
  mealYuan.value = centsToInput(settings.meal_limit_cents);
  entertainmentYuan.value = centsToInput(settings.entertainment_limit_cents);
  daysCheck.value = settings.days_check_enabled;
  if (typeList.length) {
    await selectType(typeList[0].id);
  }
}

async function selectType(id: number): Promise<void> {
  selectedId.value = id;
  rulesMessage.value = "";
  rules.value = await api.get<AttachmentRule[]>(`/api/admin/expense-types/${id}/rules`);
}

async function saveCompany(): Promise<void> {
  const name = companyName.value.trim();
  if (!name) {
    companyMessage.value = "公司名称不能为空";
    return;
  }
  savingCompany.value = true;
  companyMessage.value = "";
  try {
    const saved = await api.put<Settings>("/api/admin/settings", { name });
    companyName.value = saved.company_name ?? name;
    companyMessage.value = "已保存，员工端与凭条会同步更新";
  } catch (err) {
    companyMessage.value = err instanceof Error ? err.message : "保存失败";
  } finally {
    savingCompany.value = false;
  }
}

function addRule(): void {
  rules.value.push({
    attach_key: `custom_${Date.now()}_${rules.value.length}`,
    attach_name: "新材料",
    min_count: 1,
    allow_later: false,
    require_upload: false,
    depends_on: "none",
  });
}

function removeRule(index: number): void {
  const removed = rules.value[index];
  rules.value.splice(index, 1);
  rulesMessage.value = `已删除「${removed?.attach_name ?? "规则"}」，点「保存规则」后生效`;
}

async function saveRules(): Promise<void> {
  if (!selectedId.value) {
    return;
  }
  savingRules.value = true;
  rulesMessage.value = "";
  try {
    const saved = await api.put<{ rules: AttachmentRule[] }>(
      `/api/admin/expense-types/${selectedId.value}/rules`,
      rules.value.map((rule) => ({
        attach_key: rule.attach_key,
        attach_name: rule.attach_name,
        min_count: Number(rule.min_count) || 0,
        allow_later: rule.allow_later,
        require_upload: rule.require_upload,
        depends_on: rule.depends_on,
      })),
    );
    rules.value = saved.rules;
    rulesMessage.value = "已保存";
  } catch (err) {
    rulesMessage.value = err instanceof Error ? err.message : "保存失败";
  } finally {
    savingRules.value = false;
  }
}

async function saveSettings(): Promise<void> {
  savingSettings.value = true;
  settingsMessage.value = "";
  try {
    await api.put<Settings>("/api/admin/settings", {
      hotel_limit_cents: Math.round(Number(hotelYuan.value) * 100),
      meal_limit_cents: Math.round(Number(mealYuan.value) * 100),
      entertainment_limit_cents: Math.round(Number(entertainmentYuan.value) * 100),
      days_check_enabled: daysCheck.value,
    });
    settingsMessage.value = "已保存";
  } catch (err) {
    settingsMessage.value = err instanceof Error ? err.message : "保存失败";
  } finally {
    savingSettings.value = false;
  }
}

async function copyLink(): Promise<void> {
  const absolute = portalUrl.value.startsWith("http")
    ? portalUrl.value
    : `${location.origin}${portalUrl.value}`;
  try {
    await navigator.clipboard.writeText(absolute);
    copyMessage.value = `已复制：${absolute}`;
  } catch {
    copyMessage.value = absolute;
  }
}

onMounted(load);
</script>

<style scoped>
.config {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 980px;
}

.card-head {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 14px;
}

.card-head h2 {
  margin: 0;
  font-size: 15px;
  font-weight: 650;
  color: var(--ink);
}

.hint {
  color: var(--ink-3);
  font-size: 12px;
}

/* 公司信息 */
.company-card {
  border: 1px solid transparent;
  background:
    linear-gradient(var(--surface), var(--surface)) padding-box,
    linear-gradient(110deg, #c7d5ff, #e8eeff 60%, #fff) border-box;
}

.company-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.company-input {
  width: 320px;
  height: 38px;
  font-size: 14px;
}

.message-inline {
  font-size: 12px;
  color: #067647;
}

/* 费用类型 */
.type-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.type-tab {
  border: 1px solid var(--line);
  background: var(--surface);
  border-radius: 999px;
  padding: 7px 16px;
  font-size: 13px;
  color: var(--ink-2);
  cursor: pointer;
  transition: all 0.15s ease;
  font-family: inherit;
}

.type-tab:hover {
  border-color: #c7d5ff;
  color: var(--brand-600);
}

.type-tab.active {
  border-color: var(--brand);
  color: var(--brand);
  background: var(--brand-050);
  font-weight: 600;
}

/* 规则表 */
.table-wrap {
  overflow-x: auto;
  border-radius: var(--radius-sm);
}

.rule-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 13px;
}

.rule-table th {
  text-align: left;
  color: var(--ink-3);
  font-weight: 500;
  font-size: 12px;
  padding: 9px 10px;
  background: var(--surface-2);
  white-space: nowrap;
}

.rule-table th:first-child {
  border-radius: 10px 0 0 10px;
}

.rule-table th:last-child {
  border-radius: 0 10px 10px 0;
}

.rule-table td {
  padding: 9px 10px;
  border-bottom: 1px solid var(--line-soft);
  vertical-align: middle;
}

.rule-table tbody tr:hover {
  background: #fafbff;
}

.rule-table .num {
  width: 96px;
  text-align: right;
}

.rule-table .center {
  width: 84px;
  text-align: center;
}

.rule-table .name-col {
  min-width: 190px;
}

.rule-table .source-col {
  width: 150px;
}

.rule-table .ops {
  width: 64px;
  text-align: right;
}

.text {
  width: 100%;
  height: 34px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 0 10px;
  font-size: 13px;
  font-family: inherit;
  color: var(--ink);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.num-input {
  width: 62px;
  height: 34px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 0 8px;
  font-size: 13px;
  font-family: inherit;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.select {
  height: 34px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 0 8px;
  background: var(--surface);
  font-size: 13px;
  font-family: inherit;
  color: var(--ink);
}

.text:focus,
.num-input:focus,
.select:focus {
  outline: none;
  border-color: var(--brand);
  box-shadow: 0 0 0 3px var(--brand-050);
}

.check {
  width: 16px;
  height: 16px;
  accent-color: var(--brand);
  cursor: pointer;
}

.link-danger {
  border: none;
  background: none;
  color: var(--danger);
  font-size: 13px;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 6px;
}

.link-danger:hover {
  background: var(--danger-bg);
}

.row-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-top: 14px;
}

.row-actions.end {
  justify-content: flex-end;
}

/* 阈值 */
.settings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.setting {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
  color: var(--ink-2);
}

.setting input {
  height: 38px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 0 10px;
  font-size: 14px;
  font-family: inherit;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}

.setting input:focus {
  outline: none;
  border-color: var(--brand);
  box-shadow: 0 0 0 3px var(--brand-050);
}

.setting.checkbox {
  flex-direction: row;
  align-items: center;
  gap: 8px;
  padding-top: 22px;
}

.setting.checkbox input {
  width: 16px;
  height: 16px;
  accent-color: var(--brand);
}

/* 门户链接 */
.portal {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.portal-url {
  flex: 1;
  min-width: 260px;
  background: var(--surface-2);
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 10px 12px;
  font-size: 13px;
  font-family: var(--font-mono);
  color: var(--ink-2);
  word-break: break-all;
}

.message {
  margin: 10px 0 0;
  font-size: 13px;
  color: #067647;
}

.company-row .company-input {
  width: 320px;
  flex: 0 0 auto;
}

/* Refined configuration workspace */
.config {
  max-width: 1040px;
  gap: 14px;
}

.page-head {
  align-items: center;
  margin-bottom: 2px;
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

.live-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 10px;
  border: 1px solid #d7eadf;
  border-radius: 9px;
  background: #f8fdf9;
  color: #067647;
  font-size: 10px;
  font-weight: 550;
  white-space: nowrap;
}

.live-pill i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--success);
  box-shadow: 0 0 0 3px rgb(18 183 106 / 10%);
}

.head-actions .btn {
  height: 32px;
  padding: 0 11px;
  font-size: 11px;
  text-decoration: none;
}

.config-nav {
  position: sticky;
  top: 12px;
  z-index: 8;
  display: flex;
  align-items: center;
  gap: 5px;
  align-self: flex-start;
  padding: 5px;
  border: 1px solid rgb(228 231 236 / 92%);
  border-radius: 12px;
  background: rgb(255 255 255 / 90%);
  box-shadow: 0 8px 22px -20px rgb(16 24 40 / 38%);
  backdrop-filter: blur(14px);
}

.config-nav a {
  padding: 6px 10px;
  border-radius: 8px;
  color: var(--ink-3);
  font-size: 10px;
  text-decoration: none;
  transition:
    background 0.15s ease,
    color 0.15s ease;
}

.config-nav a:hover {
  background: var(--brand-050);
  color: var(--brand-600);
}

.config > .card {
  padding: 20px 22px;
  border-color: #e3e8f0;
  scroll-margin-top: 68px;
}

.config > .card:hover {
  border-color: #d8e0ed;
  box-shadow: 0 12px 28px -28px rgb(16 24 40 / 36%);
}

.card-head {
  align-items: center;
  gap: 9px;
  margin-bottom: 16px;
}

.card-head h2 {
  font-size: 15px;
}

.card-icon {
  width: 30px;
  height: 30px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: var(--brand-050);
  color: var(--brand);
}

.card-icon.green {
  background: var(--success-bg);
  color: #078352;
}

.card-icon.orange {
  background: var(--warn-bg);
  color: #b54708;
}

.card-icon.purple {
  background: #f4f3ff;
  color: #5b46d6;
}

.card-icon svg {
  width: 16px;
  height: 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.65;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.company-card {
  background:
    radial-gradient(340px 140px at 100% 0%, rgb(47 91 234 / 6%), transparent 68%),
    var(--surface) padding-box;
}

.company-row {
  gap: 10px;
  padding: 13px;
  border: 1px solid #edf0f5;
  border-radius: 11px;
  background: #fafbfd;
}

.company-input {
  width: min(360px, 100%) !important;
  height: 40px;
  border-color: #dfe4ec;
  background: #fff;
}

.company-row .btn {
  height: 40px;
}

.message-inline {
  display: inline-flex;
  align-items: center;
  padding: 4px 9px;
  border-radius: 999px;
  background: var(--success-bg);
  color: #067647;
}

.type-tabs {
  gap: 7px;
  padding: 3px 0 1px;
}

.type-tab {
  position: relative;
  min-height: 34px;
  padding: 7px 14px;
  border-color: #e1e5ec;
  background: #fff;
  color: #667085;
  font-size: 12px;
}

.type-tab:hover {
  transform: translateY(-1px);
  background: #f8faff;
}

.type-tab.active {
  border-color: #bac9f7;
  background: linear-gradient(135deg, #edf2ff, #f7f9ff);
  color: var(--brand-600);
  box-shadow: 0 5px 12px -9px rgb(47 91 234 / 50%);
}

.type-tab.active::before {
  content: "";
  width: 5px;
  height: 5px;
  margin-right: 6px;
  display: inline-block;
  border-radius: 50%;
  background: var(--brand);
  vertical-align: 1px;
}

.table-wrap {
  border: 1px solid #e9edf2;
  background: #fff;
}

.rule-table th {
  padding: 9px 11px;
  background: #f8f9fb;
  color: #7d8897;
  font-size: 10px;
  font-weight: 600;
}

.rule-table td {
  padding: 10px 11px;
  border-color: #f0f2f5;
}

.rule-table tbody tr:last-child td {
  border-bottom: none;
}

.text,
.num-input,
.select {
  height: 36px;
  border-color: #dfe4eb;
  background: #fff;
}

.text:hover,
.num-input:hover,
.select:hover {
  border-color: #c9d2df;
}

.link-danger {
  padding: 5px 7px;
  color: #cf3f35;
  font-size: 11px;
}

.row-actions {
  margin-top: 16px;
}

.row-actions .btn {
  height: 38px;
}

.settings-grid {
  gap: 10px;
  margin-bottom: 16px;
}

.setting {
  padding: 12px;
  border: 1px solid #edf0f4;
  border-radius: 11px;
  background: #fafbfd;
  font-size: 11px;
}

.setting input {
  height: 38px;
  background: #fff;
}

.setting.checkbox {
  min-height: 64px;
  padding-top: 22px;
}

.setting.checkbox span {
  line-height: 1.5;
}

.portal-card {
  background:
    radial-gradient(300px 150px at 100% 0%, rgb(91 70 214 / 6%), transparent 68%),
    var(--surface);
}

.portal {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 10px;
  align-items: end;
  padding: 13px;
  border: 1px solid #edf0f5;
  border-radius: 11px;
  background: #fafbfd;
}

.portal-field {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.portal-field > span {
  color: var(--ink-3);
  font-size: 9px;
  font-weight: 550;
  letter-spacing: 0.3px;
}

.portal-url {
  min-width: 0;
  padding: 9px 10px;
  background: #fff;
  color: var(--ink-2);
  font-size: 11px;
}

.portal .btn {
  height: 36px;
  border-style: solid;
  border-color: #d7ddf0;
  background: #fff;
}

.portal .btn svg {
  width: 14px;
  height: 14px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.message {
  display: inline-flex;
  align-items: center;
  margin: 11px 0 0;
  padding: 4px 9px;
  border-radius: 999px;
  background: var(--success-bg);
  color: #067647;
  font-size: 10px;
}

@media (max-width: 760px) {
  .page-head {
    align-items: flex-start;
  }

  .head-actions {
    flex-direction: column;
    align-items: flex-end;
  }

  .live-pill,
  .head-actions .btn {
    height: 30px;
  }

  .config-nav {
    top: 63px;
    width: 100%;
    overflow-x: auto;
    flex-wrap: nowrap;
    scrollbar-width: none;
  }

  .config-nav::-webkit-scrollbar {
    display: none;
  }

  .config-nav a {
    flex: none;
  }

  .config > .card {
    padding: 17px 15px;
  }

  .card-head {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .card-head .hint {
    width: 100%;
    margin-left: 39px;
  }

  .company-row {
    flex-direction: column;
    align-items: stretch;
  }

  .company-input {
    width: 100% !important;
  }

  .company-row .btn {
    width: 100%;
  }

  .message-inline {
    align-self: flex-start;
  }

  .table-wrap {
    overflow: visible;
    border: none;
  }

  .rule-table,
  .rule-table tbody {
    display: block;
    width: 100%;
  }

  .rule-table thead {
    display: none;
  }

  .rule-table tbody {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .rule-table tbody tr {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px 12px;
    padding: 12px;
    border: 1px solid #e7ebf1;
    border-radius: 11px;
    background: #fff;
  }

  .rule-table td {
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding: 0;
    border: none;
  }

  .rule-table td::before {
    font-size: 9px;
    color: var(--ink-3);
    font-weight: 500;
  }

  .rule-table td:nth-child(1)::before {
    content: "材料名称";
  }

  .rule-table td:nth-child(2)::before {
    content: "最少份数";
  }

  .rule-table td:nth-child(3)::before {
    content: "可稍后补";
  }

  .rule-table td:nth-child(4)::before {
    content: "需上传";
  }

  .rule-table td:nth-child(5)::before {
    content: "数量来源";
  }

  .rule-table td:nth-child(6)::before {
    content: "操作";
  }

  .rule-table td:first-child,
  .rule-table td:nth-child(5) {
    grid-column: 1 / -1;
  }

  .rule-table td.num,
  .rule-table td.center {
    width: auto;
    text-align: left;
  }

  .rule-table .num-input,
  .rule-table .select,
  .rule-table .text {
    width: 100%;
  }

  .rule-table .check {
    width: 18px;
    height: 18px;
  }

  .rule-table td.ops {
    grid-column: 1 / -1;
    width: auto;
    padding-top: 7px;
    border-top: 1px solid var(--line-soft);
  }

  .row-actions {
    flex-direction: column-reverse;
  }

  .row-actions .btn {
    width: 100%;
  }

  .row-actions.end {
    flex-direction: column;
  }

  .settings-grid {
    grid-template-columns: 1fr;
  }

  .setting.checkbox {
    min-height: auto;
    padding-top: 14px;
  }

  .portal {
    grid-template-columns: 1fr;
  }

  .portal .btn {
    width: 100%;
  }
}

/* Configuration workspace visual refresh */
.config {
  max-width: 1080px;
  gap: 16px;
}

.config .page-head {
  position: relative;
  overflow: hidden;
  align-items: flex-start;
  min-height: 142px;
  margin-bottom: 0;
  padding: 25px 27px 24px;
  border: 1px solid rgb(255 255 255 / 10%);
  border-radius: 22px;
  background:
    radial-gradient(280px 200px at 90% 0%, rgb(124 199 255 / 28%) 0%, transparent 72%),
    radial-gradient(220px 170px at 70% 110%, rgb(107 230 192 / 12%) 0%, transparent 68%),
    linear-gradient(128deg, #12225b 0%, #1b4ab0 52%, #2879c7 100%);
  box-shadow:
    0 22px 44px -30px rgb(16 54 112 / 62%),
    0 1px 0 rgb(255 255 255 / 12%) inset;
}

.config .page-head::before {
  content: "";
  position: absolute;
  top: -92px;
  right: 120px;
  width: 220px;
  height: 220px;
  border: 1px solid rgb(255 255 255 / 11%);
  border-radius: 50%;
  box-shadow:
    0 0 0 34px rgb(255 255 255 / 3%),
    0 0 0 72px rgb(255 255 255 / 2%);
  pointer-events: none;
}

.config .page-head::after {
  content: "";
  position: absolute;
  right: 0;
  bottom: 0;
  width: 46%;
  height: 3px;
  background: linear-gradient(90deg, transparent, #76b8ff 42%, #8ef0d0);
  pointer-events: none;
}

.config .head-copy {
  position: relative;
  z-index: 1;
  min-width: 0;
}

.config .page-kicker {
  margin-bottom: 8px;
  color: rgb(216 229 255 / 56%);
  letter-spacing: 0.9px;
}

.config .page-head h1 {
  color: #fff;
  font-size: 28px;
  letter-spacing: -0.4px;
}

.config .page-head .sub {
  max-width: 690px;
  margin-top: 7px;
  color: rgb(232 241 255 / 68%);
  line-height: 1.65;
}

.config .head-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 15px;
  color: rgb(226 238 255 / 54%);
  font-size: 10px;
}

.config .head-meta span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.config .head-meta i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #85f1c6;
  box-shadow: 0 0 0 4px rgb(133 241 198 / 12%);
}

.config .head-actions {
  position: relative;
  z-index: 1;
  align-self: center;
  gap: 8px;
}

.config .live-pill {
  border-color: rgb(255 255 255 / 17%);
  background: rgb(255 255 255 / 10%);
  color: #fff;
  backdrop-filter: blur(8px);
}

.config .live-pill i {
  background: #79f0bd;
  box-shadow: 0 0 0 4px rgb(121 240 189 / 14%);
}

.config .head-actions .btn {
  border-color: rgb(255 255 255 / 20%);
  background: rgb(255 255 255 / 93%);
  color: #1b4b9d;
  box-shadow: 0 10px 22px -16px rgb(0 27 80 / 70%);
}

.config .head-actions .btn:hover {
  border-color: #fff;
  background: #fff;
  color: #143d88;
}

.config-nav {
  top: 14px;
  gap: 4px;
  padding: 6px;
  border-color: #dce5f3;
  border-radius: 14px;
  background: rgb(255 255 255 / 92%);
  box-shadow:
    0 12px 28px -26px rgb(21 47 112 / 45%),
    0 1px 0 rgb(255 255 255 / 90%) inset;
}

.config-nav a {
  position: relative;
  padding: 7px 12px;
  color: #6e7a8f;
  font-weight: 550;
}

.config-nav a:hover {
  background: linear-gradient(135deg, #edf3ff, #f6f9ff);
  color: #2449c9;
}

.config-overview {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 13px;
}

.overview-card {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  gap: 13px;
  min-height: 108px;
  padding: 17px 18px;
  border: 1px solid #dfe7f3;
  border-radius: 17px;
  background: #fff;
  box-shadow: 0 12px 28px -30px rgb(21 47 112 / 38%);
  transition:
    transform 0.2s var(--ease),
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.overview-card::after {
  content: "";
  position: absolute;
  width: 92px;
  height: 92px;
  right: -46px;
  top: -50px;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.06;
}

.overview-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 30px -28px rgb(21 47 112 / 46%);
}

.overview-card.blue {
  color: #315feb;
  background:
    radial-gradient(170px 110px at 100% 0%, rgb(85 127 255 / 13%), transparent 72%),
    linear-gradient(145deg, #fff, #eff4ff);
  border-color: #d8e4ff;
}

.overview-card.green {
  color: #109d61;
  background:
    radial-gradient(170px 110px at 100% 0%, rgb(48 199 125 / 11%), transparent 72%),
    linear-gradient(145deg, #fff, #edfaf3);
  border-color: #d7eddf;
}

.overview-card.indigo {
  color: #fff;
  border-color: rgb(255 255 255 / 10%);
  background:
    radial-gradient(160px 110px at 100% 0%, rgb(142 173 255 / 25%), transparent 72%),
    linear-gradient(140deg, #1a2b6d 0%, #2a4db8 58%, #3b69dd 100%);
  box-shadow: 0 17px 32px -25px rgb(25 49 121 / 65%);
}

.overview-icon {
  width: 42px;
  height: 42px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 13px;
  background: rgb(255 255 255 / 72%);
  box-shadow: 0 8px 16px -13px currentColor;
}

.overview-card.indigo .overview-icon {
  border: 1px solid rgb(255 255 255 / 14%);
  background: rgb(255 255 255 / 11%);
  color: #dfe8ff;
}

.overview-icon svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.65;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.overview-card > div {
  position: relative;
  z-index: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.overview-label {
  color: var(--ink-3);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.overview-card.indigo .overview-label {
  color: rgb(229 237 255 / 58%);
}

.overview-card b {
  margin: 2px 0 1px;
  color: var(--ink);
  font-size: 26px;
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.5px;
  font-variant-numeric: tabular-nums;
}

.overview-card.blue b {
  color: #2449c9;
}

.overview-card.green b {
  color: #067647;
}

.overview-card.indigo b {
  color: #fff;
}

.overview-card b em {
  color: var(--ink-3);
  font-size: 11px;
  font-style: normal;
  font-weight: 500;
  letter-spacing: 0;
}

.overview-card.blue b em,
.overview-card.green b em {
  color: #8794a8;
}

.overview-card.indigo b em {
  color: rgb(230 238 255 / 55%);
}

.overview-card small {
  overflow: hidden;
  color: #8a95a6;
  font-size: 9px;
  line-height: 1.45;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.overview-card.indigo small {
  color: rgb(226 235 255 / 54%);
}

.status-value {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  margin-top: 5px !important;
  margin-bottom: 3px !important;
  font-size: 17px !important;
  letter-spacing: 0 !important;
}

.status-value i {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #80f0c1;
  box-shadow: 0 0 0 5px rgb(128 240 193 / 12%);
}

.config > .card {
  position: relative;
  overflow: hidden;
  border-color: #dfe6f1;
  border-radius: 17px;
  background:
    radial-gradient(250px 140px at 100% 0%, rgb(47 91 234 / 3%), transparent 72%),
    #fff;
  box-shadow: 0 12px 32px -34px rgb(20 43 105 / 38%);
}

.config > .card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 22px;
  width: 44px;
  height: 3px;
  border-radius: 0 0 4px 4px;
  background: linear-gradient(90deg, #4e76f2, #9bb3ff);
  opacity: 0.88;
}

.config > #types::before {
  background: linear-gradient(90deg, #2f5bea, #73a1ff);
}

.config > #rules::before {
  background: linear-gradient(90deg, #12b76a, #8ce3ba);
}

.config > #standards::before {
  background: linear-gradient(90deg, #f79009, #ffd07c);
}

.config > #portal::before {
  background: linear-gradient(90deg, #5b46d6, #a99cf4);
}

.config .card-head h2 {
  font-size: 16px;
}

.card-icon {
  width: 33px;
  height: 33px;
  border-radius: 10px;
  box-shadow: 0 7px 14px -12px currentColor;
}

.company-card {
  background:
    radial-gradient(340px 150px at 100% 0%, rgb(47 91 234 / 8%), transparent 70%),
    linear-gradient(145deg, #fff, #f8faff) padding-box !important;
}

.company-row {
  border-color: #dce5f4;
  background:
    linear-gradient(135deg, rgb(244 248 255 / 90%), rgb(251 252 255 / 94%));
}

.company-input {
  border-color: #cfdbef;
  box-shadow: 0 6px 14px -16px rgb(24 57 158 / 42%);
}

.message-inline {
  border: 1px solid #cae8d8;
  box-shadow: 0 6px 14px -15px rgb(6 118 71 / 45%);
}

.type-tab {
  min-height: 36px;
  border-color: #dce3ef;
  background: linear-gradient(180deg, #fff, #fafbfe);
}

.type-tab:hover {
  border-color: #b9c9f4;
  background: #f5f8ff;
}

.type-tab.active {
  border-color: transparent;
  background: linear-gradient(135deg, #2d57df 0%, #4775ee 100%);
  color: #fff;
  box-shadow: 0 9px 18px -12px rgb(47 91 234 / 72%);
}

.type-tab.active::before {
  background: #b6cbff;
  box-shadow: 0 0 0 3px rgb(255 255 255 / 12%);
}

.table-wrap {
  border-color: #dce4ef;
  box-shadow: 0 9px 22px -26px rgb(22 45 104 / 34%);
}

.rule-table th {
  background: linear-gradient(180deg, #f9fafe, #f4f7fc);
}

.rule-table tbody tr:hover {
  background: #f7f9ff;
}

.row-actions .btn-primary {
  min-width: 106px;
}

.settings-grid .setting {
  position: relative;
  overflow: hidden;
  border-color: #e2e7f0;
  background: linear-gradient(150deg, #fff 0%, #f7f9fd 100%);
}

.settings-grid .setting::after {
  content: "";
  position: absolute;
  width: 52px;
  height: 52px;
  right: -28px;
  top: -30px;
  border-radius: 50%;
  background: rgb(247 144 9 / 7%);
}

.settings-grid .setting.checkbox {
  background:
    linear-gradient(135deg, #fffaf2 0%, #fffdf9 100%);
  border-color: #f0e2cc;
}

.portal {
  border-color: #dce1f5;
  background:
    radial-gradient(180px 100px at 100% 0%, rgb(91 70 214 / 10%), transparent 72%),
    linear-gradient(145deg, #faf9ff, #f7f9ff);
}

.portal-url {
  border-color: #d9e1f0;
  box-shadow: 0 7px 15px -18px rgb(47 91 234 / 42%);
}

.message {
  border: 1px solid #cbe8d8;
}

@media (max-width: 960px) {
  .config .page-head {
    min-height: auto;
    padding: 23px 22px;
    border-radius: 20px;
  }

  .config-overview {
    grid-template-columns: 1fr;
  }

  .overview-card {
    min-height: 94px;
  }
}

@media (max-width: 760px) {
  .config .page-head {
    flex-direction: column;
    align-items: stretch;
    gap: 17px;
    padding: 21px 18px;
    border-radius: 18px;
  }

  .config .page-head h1 {
    font-size: 24px;
  }

  .config .head-actions {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }

  .config .live-pill,
  .config .head-actions .btn {
    height: 34px;
  }

  .config-nav {
    top: 62px;
  }
}

@media (max-width: 520px) {
  .config .page-head .sub {
    max-width: none;
  }

  .config .head-meta {
    gap: 8px 12px;
    margin-top: 12px;
    font-size: 9px;
  }

  .overview-card {
    min-height: 88px;
    padding: 14px 15px;
  }

  .overview-icon {
    width: 38px;
    height: 38px;
    border-radius: 11px;
  }
}
</style>
