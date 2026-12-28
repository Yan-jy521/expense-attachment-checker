<template>
  <div class="new-check">
    <header class="head">
      <div class="topbar">
        <RouterLink :to="`/p/${token}`" class="back">
          <span aria-hidden="true">‹</span>
          返回
        </RouterLink>
        <span class="self-check">材料齐 · 自查</span>
      </div>
      <p class="eyebrow">第 1 步</p>
      <div class="title-row">
        <div>
          <h1>{{ typeName || "新建单据" }}</h1>
          <p class="intro">先填好报销信息，下一步按清单核对材料。</p>
        </div>
        <span v-if="typeName" class="type-chip">{{ typeName }}</span>
      </div>
      <ol class="steps">
        <li class="done"><span>1</span>选类型</li>
        <li class="active"><span>2</span>填信息</li>
        <li><span>3</span>传材料</li>
        <li><span>4</span>出凭条</li>
      </ol>
    </header>

    <div v-if="!typeId" class="state">
      <p>没有选择费用类型，请回到首页重新选择。</p>
      <RouterLink :to="`/p/${token}`" class="link">回首页</RouterLink>
    </div>

    <form v-else class="form" @submit.prevent="submit">
      <section class="card">
        <div class="section-head">
          <span class="section-no">01</span>
          <div>
            <h2>基本信息</h2>
            <p>用于生成自查凭条</p>
          </div>
        </div>
        <label class="field">
          <span class="label">姓名<i class="req">必填</i></span>
          <input v-model="form.employee_name" data-field="employee_name" maxlength="32" placeholder="输入你的姓名" />
        </label>
        <label class="field">
          <span class="label">部门</span>
          <input v-model="form.dept" data-field="dept" maxlength="32" placeholder="选填，如 市场部" />
        </label>
      </section>

      <section class="card">
        <div class="section-head">
          <span class="section-no">02</span>
          <div>
            <h2>报销信息</h2>
            <p>金额将显示在最终凭条上</p>
          </div>
        </div>
        <div v-if="isTravel || isEntertainment" class="grid">
          <label v-if="isTravel" class="field">
            <span class="label">出差天数</span>
            <div class="number-field">
              <input v-model="form.trip_days" data-field="trip_days" type="number" min="0" step="1" />
              <span>天</span>
            </div>
          </label>
          <label v-if="isTravel" class="field">
            <span class="label">住宿晚数</span>
            <div class="number-field">
              <input v-model="form.hotel_nights" data-field="hotel_nights" type="number" min="0" step="1" />
              <span>晚</span>
            </div>
          </label>
          <label v-if="isEntertainment" class="field">
            <span class="label">招待人数</span>
            <div class="number-field">
              <input v-model="form.people_count" data-field="people_count" type="number" min="0" step="1" />
              <span>人</span>
            </div>
          </label>
        </div>
        <label class="field">
          <span class="label">报销金额（元）<i class="req">必填</i></span>
          <div class="money">
            <span class="unit">¥</span>
            <input
              v-model="form.amount"
              data-field="amount"
              inputmode="decimal"
              placeholder="例如 1280.00"
            />
          </div>
        </label>
        <label class="field">
          <span class="label">事由</span>
          <input v-model="form.note" data-field="note" maxlength="100" placeholder="选填，如 客户拜访" />
        </label>
      </section>

      <p v-if="error" class="error" role="alert">
        <span aria-hidden="true">!</span>
        {{ error }}
      </p>
    </form>

    <div v-if="typeId" class="bar">
      <div class="bar-copy">
        <b>下一步</b>
        <span>对照材料清单，看看还缺什么</span>
      </div>
      <button
        type="button"
        class="btn btn-primary"
        data-field="submit"
        :disabled="submitting"
        @click="submit"
      >
        {{ submitting ? "提交中…" : "下一步：看材料清单" }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api } from "../../api/client";

const props = defineProps<{ token: string }>();
const route = useRoute();
const router = useRouter();

const typeId = computed(() => {
  const raw = Number(route.query.type);
  return Number.isInteger(raw) && raw > 0 ? raw : 0;
});
const typeName = computed(() => String(route.query.name ?? ""));
const typeCode = computed(() => String(route.query.code ?? ""));

const isTravel = computed(() => typeCode.value === "travel");
const isEntertainment = computed(() => typeCode.value === "entertainment");

const form = reactive({
  employee_name: "",
  dept: "",
  trip_days: "0",
  hotel_nights: "0",
  people_count: "0",
  amount: "",
  note: "",
});

const error = ref("");
const submitting = ref(false);

function toInt(value: string): number {
  const n = parseInt(value, 10);
  return Number.isFinite(n) && n > 0 ? n : 0;
}

async function submit(): Promise<void> {
  error.value = "";
  if (!form.employee_name.trim()) {
    error.value = "请填写姓名";
    return;
  }
  const yuan = Number(form.amount);
  if (!Number.isFinite(yuan) || yuan <= 0) {
    error.value = "请填写正确的金额";
    return;
  }

  submitting.value = true;
  try {
    if (!typeCode.value) {
      error.value = "费用类型无效，请回到首页重新选择";
      return;
    }
    const created = await api.post<{ check_id: number; access_token: string }>(
      `/api/portal/${props.token}/checks`,
      {
        employee_name: form.employee_name.trim(),
        dept: form.dept.trim(),
        note: form.note.trim(),
        scene: "individual",
        invoice_type: "digital",
        expense_type_codes: [typeCode.value],
        trip_days: isTravel.value ? toInt(form.trip_days) : 0,
        hotel_nights: isTravel.value ? toInt(form.hotel_nights) : 0,
        people: isEntertainment.value ? toInt(form.people_count) : 1,
        amount_cents: Math.round(yuan * 100),
      },
    );
    await router.push(
      `/p/${props.token}/checks/${created.check_id}?access=${encodeURIComponent(created.access_token)}`,
    );
  } catch (err) {
    error.value = err instanceof Error ? err.message : "提交失败，请重试";
  } finally {
    submitting.value = false;
  }
}
</script>

<style scoped>
.new-check {
  max-width: 720px;
  margin: 0 auto;
  padding-bottom: 104px;
  min-height: 100vh;
  background:
    linear-gradient(180deg, #eef3ff 0, transparent 260px),
    var(--surface-2);
  box-shadow: 0 0 60px -42px rgb(16 24 40 / 45%);
}

.head {
  position: relative;
  overflow: hidden;
  background:
    radial-gradient(340px 200px at 90% 0%, rgb(255 255 255 / 16%) 0%, transparent 65%),
    linear-gradient(145deg, #18399e 0%, #2f5bea 54%, #6288ff 100%);
  color: #fff;
  padding: 17px 20px 22px;
  border-radius: 0 0 28px 28px;
}

.head::after {
  content: "";
  position: absolute;
  width: 160px;
  height: 160px;
  right: -84px;
  bottom: -92px;
  border: 1px solid rgb(255 255 255 / 14%);
  border-radius: 50%;
  box-shadow: 0 0 0 26px rgb(255 255 255 / 4%);
}

.topbar {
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
  color: rgb(255 255 255 / 76%);
  text-decoration: none;
  font-size: 13px;
}

.back span {
  font-size: 20px;
  line-height: 1;
  transform: translateY(-1px);
}

.back:hover {
  color: #fff;
}

.self-check {
  color: rgb(255 255 255 / 54%);
  font-size: 10px;
  letter-spacing: 0.6px;
}

.eyebrow {
  position: relative;
  z-index: 1;
  margin: 24px 0 4px;
  color: rgb(255 255 255 / 56%);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 1.5px;
}

.title-row {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
}

.head h1 {
  margin: 0;
  font-size: 25px;
  font-weight: 700;
  letter-spacing: -0.4px;
}

.intro {
  margin: 5px 0 0;
  color: rgb(255 255 255 / 68%);
  font-size: 12px;
}

.type-chip {
  flex: none;
  margin-top: 2px;
  padding: 4px 10px;
  border: 1px solid rgb(255 255 255 / 18%);
  border-radius: 999px;
  background: rgb(255 255 255 / 10%);
  color: rgb(255 255 255 / 82%);
  font-size: 10px;
}

.steps {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 2px;
  list-style: none;
  margin: 22px 0 0;
  padding: 0;
  font-size: 11px;
  color: rgb(255 255 255 / 48%);
}

.steps li {
  position: relative;
  display: flex;
  align-items: center;
  gap: 4px;
  flex: 1;
  white-space: nowrap;
}

.steps li:not(:last-child)::after {
  content: "";
  flex: 1;
  height: 1px;
  margin: 0 3px;
  background: rgb(255 255 255 / 16%);
}

.steps li span {
  width: 18px;
  height: 18px;
  flex: none;
  border-radius: 50%;
  display: grid;
  place-items: center;
  border: 1px solid rgb(255 255 255 / 45%);
  font-size: 10px;
}

.steps li.done span {
  background: rgb(255 255 255 / 25%);
  border-color: transparent;
}

.steps li.active {
  color: #fff;
  font-weight: 600;
}

.steps li.active span {
  background: #fff;
  color: var(--brand);
  border-color: transparent;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px 16px 0;
}

.card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: 0 8px 24px -22px rgb(16 24 40 / 34%);
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.section-head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 2px;
}

.section-no {
  width: 30px;
  height: 30px;
  flex: none;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: var(--brand-050);
  color: var(--brand);
  font-size: 10px;
  font-weight: 750;
  letter-spacing: 0.4px;
}

.section-head h2 {
  margin: 0;
  font-size: 14px;
  font-weight: 650;
  color: var(--ink);
  line-height: 1.35;
}

.section-head p {
  margin: 1px 0 0;
  color: var(--ink-3);
  font-size: 10px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.label {
  font-size: 12px;
  color: var(--ink-2);
  display: flex;
  align-items: center;
  gap: 6px;
}

.req {
  font-style: normal;
  font-size: 10px;
  color: var(--danger);
  background: var(--danger-bg);
  border-radius: 4px;
  padding: 1px 5px;
}

.field input {
  height: 44px;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 0 12px;
  font-size: 15px;
  font-family: inherit;
  color: var(--ink);
  background: var(--surface);
  transition:
    border-color 0.15s ease,
    box-shadow 0.15s ease;
}

.field input::placeholder {
  color: #b4bbc7;
  font-size: 13px;
}

.field input:hover {
  border-color: #cbd3df;
}

.field input:focus {
  outline: none;
  border-color: var(--brand);
  box-shadow: 0 0 0 4px rgb(47 91 234 / 9%);
}

.number-field {
  position: relative;
}

.number-field input {
  width: 100%;
  padding-right: 34px;
}

.number-field span {
  position: absolute;
  right: 12px;
  top: 50%;
  color: var(--ink-3);
  font-size: 11px;
  transform: translateY(-50%);
  pointer-events: none;
}

.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.money {
  display: flex;
  align-items: center;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding-left: 12px;
  background: var(--surface);
  transition:
    border-color 0.15s ease,
    box-shadow 0.15s ease;
}

.money:hover {
  border-color: #cbd3df;
}

.money:focus-within {
  border-color: var(--brand);
  box-shadow: 0 0 0 4px rgb(47 91 234 / 9%);
}

.unit {
  color: var(--brand);
  font-size: 15px;
  font-weight: 650;
}

.money input {
  border: none;
  box-shadow: none;
  flex: 1;
  font-variant-numeric: tabular-nums;
}

.money input:focus {
  box-shadow: none;
}

.state {
  padding: 40px 18px;
  text-align: center;
  color: var(--ink-3);
}

.link {
  color: var(--brand);
}

.error {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--danger);
  font-size: 13px;
  margin: 0;
  padding: 10px 12px;
  border: 1px solid #f7d3cf;
  border-radius: var(--radius-sm);
  background: var(--danger-bg);
}

.error span {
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

.bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 12px 14px calc(12px + env(safe-area-inset-bottom));
  background: rgb(255 255 255 / 92%);
  backdrop-filter: blur(8px);
  border-top: 1px solid var(--line);
  max-width: 720px;
  margin: 0 auto;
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
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bar .btn {
  width: auto;
  min-width: 220px;
  height: 46px;
  font-size: 15px;
}

@media (max-width: 520px) {
  .head {
    padding-right: 18px;
    padding-left: 18px;
  }

  .steps {
    font-size: 10px;
  }

  .steps li:not(:last-child)::after {
    margin: 0;
  }

  .form {
    padding-right: 14px;
    padding-left: 14px;
  }

  .card {
    padding: 16px;
  }

  .bar-copy {
    display: none;
  }

  .bar .btn {
    width: 100%;
  }
}
</style>
