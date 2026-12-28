<template>
  <div class="portal-home">
    <header class="hero">
      <div class="brand">
        <span class="brand-mark">材</span>
        <span class="brand-text">
          <b>材料齐</b>
          <small>报销附件自查</small>
        </span>
        <span class="brand-tag">提交前检查</span>
      </div>
      <p class="eyebrow">今天也一次报对</p>
      <h1>{{ info?.company_name || "报销附件自查" }}</h1>
      <p class="hero-hint">选一个费用类型，按清单备齐材料，少一次退回，多一份安心。</p>
      <div class="hero-meta">
        <span><i class="status-dot" />在线可用</span>
        <span v-if="info?.expense_types">{{ info.expense_types.length }} 类报销</span>
      </div>
    </header>

    <main class="body" :aria-busy="loading">
      <section class="flow-card" aria-label="自查流程">
        <div class="flow-step">
          <span>1</span>
          <div><b>选费用</b><small>找到本次类型</small></div>
        </div>
        <i class="flow-line" />
        <div class="flow-step">
          <span>2</span>
          <div><b>对清单</b><small>补齐所需材料</small></div>
        </div>
        <i class="flow-line" />
        <div class="flow-step">
          <span>3</span>
          <div><b>拿凭条</b><small>随报销单一并提交</small></div>
        </div>
      </section>

      <div v-if="loading" class="grid" aria-hidden="true">
        <div v-for="n in 4" :key="n" class="skeleton">
          <span class="sk-icon" />
          <span class="sk-line" />
          <span class="sk-line short" />
        </div>
      </div>

      <div v-else-if="error" class="state-card">
        <span class="state-icon">!</span>
        <div>
          <p class="error-title">页面暂时没有打开</p>
          <p class="error">加载失败：{{ error }}</p>
        </div>
        <button type="button" class="btn btn-primary" @click="load">重试</button>
      </div>

      <template v-else>
        <div class="section-head">
          <div>
            <h2>选择报销类型</h2>
            <p>材料要求以财务最新配置为准</p>
          </div>
          <span>{{ info?.expense_types?.length ?? 0 }} 项</span>
        </div>

        <div class="grid">
          <RouterLink
            v-for="(item, index) in info?.expense_types ?? []"
            :key="item.id"
            class="type-card"
            :to="`/p/${token}/new?type=${item.id}&name=${encodeURIComponent(item.name)}&code=${item.code}`"
          >
            <span class="type-icon" :class="`tone-${index % 4}`">{{ item.name.slice(0, 1) }}</span>
            <span class="type-copy">
              <span class="type-name">{{ item.name }}</span>
              <span class="type-sub">查看材料清单</span>
            </span>
            <span class="type-arrow" aria-hidden="true">›</span>
          </RouterLink>
        </div>

        <p v-if="(info?.expense_types?.length ?? 0) === 0" class="state">
          还没有配置费用类型，请联系财务。
        </p>
      </template>

      <p class="foot">查完材料再提报销，财务少翻一遍附件</p>
    </main>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { api } from "../../api/client";
import type { PortalInfo } from "../../api/types";

const props = defineProps<{ token: string }>();

const info = ref<PortalInfo | null>(null);
const loading = ref(true);
const error = ref("");

async function load(): Promise<void> {
  loading.value = true;
  error.value = "";
  try {
    info.value = await api.get<PortalInfo>(`/api/portal/${props.token}`);
  } catch (err) {
    error.value = err instanceof Error ? err.message : "未知错误";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<style scoped>
.portal-home {
  max-width: 720px;
  margin: 0 auto;
  min-height: 100vh;
  background:
    linear-gradient(180deg, #eef3ff 0, transparent 280px),
    var(--surface-2);
  box-shadow: 0 0 60px -42px rgb(16 24 40 / 45%);
}

.hero {
  position: relative;
  overflow: hidden;
  background:
    radial-gradient(360px 220px at 88% 8%, rgb(255 255 255 / 16%) 0%, transparent 64%),
    linear-gradient(145deg, #18399e 0%, #2f5bea 52%, #6288ff 100%);
  color: #fff;
  padding: 20px 20px 54px;
  border-radius: 0 0 30px 30px;
}

.hero::after {
  content: "";
  position: absolute;
  width: 180px;
  height: 180px;
  right: -76px;
  bottom: -104px;
  border: 1px solid rgb(255 255 255 / 16%);
  border-radius: 50%;
  box-shadow:
    0 0 0 24px rgb(255 255 255 / 4%),
    0 0 0 52px rgb(255 255 255 / 3%);
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 30px;
  position: relative;
  z-index: 1;
}

.brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  background: rgb(255 255 255 / 94%);
  color: var(--brand);
  font-size: 15px;
  font-weight: 800;
  display: grid;
  place-items: center;
  box-shadow: 0 7px 18px -8px rgb(0 0 0 / 55%);
}

.brand-text {
  display: flex;
  align-items: baseline;
  gap: 7px;
  letter-spacing: 0.2px;
}

.brand-text b {
  font-size: 15px;
  font-weight: 700;
}

.brand-text small {
  font-size: 11px;
  color: rgb(255 255 255 / 66%);
}

.brand-tag {
  margin-left: auto;
  padding: 4px 9px;
  border: 1px solid rgb(255 255 255 / 20%);
  border-radius: 999px;
  background: rgb(255 255 255 / 10%);
  color: rgb(255 255 255 / 78%);
  font-size: 10px;
  letter-spacing: 0.4px;
}

.eyebrow {
  position: relative;
  z-index: 1;
  margin: 0 0 5px;
  color: rgb(255 255 255 / 62%);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1.8px;
}

.hero h1 {
  position: relative;
  z-index: 1;
  margin: 0 0 8px;
  max-width: 570px;
  font-size: clamp(25px, 5vw, 34px);
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.5px;
}

.hero-hint {
  position: relative;
  z-index: 1;
  max-width: 530px;
  margin: 0;
  font-size: 13px;
  line-height: 1.7;
  color: rgb(255 255 255 / 76%);
}

.hero-meta {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 18px;
  color: rgb(255 255 255 / 68%);
  font-size: 11px;
}

.hero-meta span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #82f1bd;
  box-shadow: 0 0 0 4px rgb(130 241 189 / 13%);
}

.body {
  position: relative;
  z-index: 2;
  padding: 0 18px 40px;
  margin-top: -31px;
}

.flow-card {
  display: grid;
  grid-template-columns: 1fr auto 1fr auto 1fr;
  align-items: center;
  gap: 8px;
  padding: 14px 16px;
  margin-bottom: 22px;
  border: 1px solid rgb(228 231 236 / 90%);
  border-radius: 16px;
  background: rgb(255 255 255 / 96%);
  box-shadow: 0 14px 30px -24px rgb(16 24 40 / 45%);
  backdrop-filter: blur(10px);
}

.flow-step {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.flow-step > span {
  width: 26px;
  height: 26px;
  flex: none;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: var(--brand-050);
  color: var(--brand);
  font-size: 11px;
  font-weight: 700;
}

.flow-step div {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.flow-step b {
  font-size: 11px;
  font-weight: 650;
  color: var(--ink);
  white-space: nowrap;
}

.flow-step small {
  color: var(--ink-3);
  font-size: 9px;
  white-space: nowrap;
}

.flow-line {
  width: 12px;
  height: 1px;
  background: var(--line);
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin: 0 2px 11px;
}

.section-head h2 {
  margin: 0;
  font-size: 15px;
  font-weight: 650;
  letter-spacing: 0.1px;
}

.section-head p {
  margin: 2px 0 0;
  color: var(--ink-3);
  font-size: 11px;
}

.section-head > span {
  color: var(--ink-3);
  font-size: 11px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 10px;
}

.type-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 11px;
  min-height: 82px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  padding: 14px 38px 14px 14px;
  color: inherit;
  text-decoration: none;
  transition:
    transform 0.2s var(--ease),
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.type-card:hover {
  transform: translateY(-2px);
  border-color: #c8d5ff;
  box-shadow: 0 14px 28px -18px rgb(16 24 40 / 38%);
}

.type-card:active {
  transform: translateY(0);
}

.type-icon {
  width: 42px;
  height: 42px;
  flex: none;
  border-radius: 13px;
  display: grid;
  place-items: center;
  font-size: 16px;
  font-weight: 700;
}

.tone-0 {
  background: var(--brand-050);
  color: var(--brand);
}

.tone-1 {
  background: var(--success-bg);
  color: #067647;
}

.tone-2 {
  background: var(--warn-bg);
  color: #b54708;
}

.tone-3 {
  background: #f4f3ff;
  color: #5b46d6;
}

.type-name {
  display: block;
  font-size: 14px;
  font-weight: 650;
  color: var(--ink);
  line-height: 1.35;
}

.type-copy {
  min-width: 0;
}

.type-sub {
  display: block;
  margin-top: 3px;
  font-size: 11px;
  color: var(--ink-3);
}

.type-arrow {
  position: absolute;
  right: 13px;
  top: 50%;
  color: #b3bcc9;
  font-size: 22px;
  line-height: 1;
  transform: translateY(-52%);
  transition: transform 0.2s var(--ease), color 0.2s ease;
}

.type-card:hover .type-arrow {
  color: var(--brand);
  transform: translate(2px, -52%);
}

.skeleton {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 14px;
}

.sk-icon,
.sk-line {
  display: block;
  border-radius: 8px;
  background: linear-gradient(90deg, #eef1f6 25%, #f7f9fc 50%, #eef1f6 75%);
  background-size: 200% 100%;
  animation: shimmer 1.3s infinite linear;
}

.sk-icon {
  width: 36px;
  height: 36px;
  border-radius: 11px;
}

.sk-line {
  height: 12px;
  width: 70%;
}

.sk-line.short {
  width: 45%;
  height: 10px;
}

@keyframes shimmer {
  from {
    background-position: 200% 0;
  }

  to {
    background-position: -200% 0;
  }
}

.state-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 26px 20px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.state-icon {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--danger-bg);
  color: var(--danger);
  font-size: 20px;
  font-weight: 700;
}

.state {
  margin-top: 18px;
  text-align: center;
  color: var(--ink-3);
  font-size: 13px;
}

.error-title {
  margin: 0 0 3px;
  color: var(--ink);
  font-size: 14px;
  font-weight: 650;
}

.error {
  margin: 0;
  color: var(--ink-3);
  font-size: 12px;
}

.foot {
  margin: 24px 0 0;
  text-align: center;
  font-size: 11px;
  color: #b0b6c2;
}

@media (max-width: 520px) {
  .hero {
    padding-right: 18px;
    padding-left: 18px;
  }

  .brand-text small,
  .brand-tag {
    display: none;
  }

  .flow-card {
    gap: 5px;
    padding: 12px;
  }

  .flow-step {
    gap: 5px;
  }

  .flow-step small,
  .flow-line {
    display: none;
  }

  .flow-step > span {
    width: 22px;
    height: 22px;
    border-radius: 7px;
  }

  .flow-step b {
    font-size: 10px;
  }

  .grid {
    grid-template-columns: 1fr 1fr;
  }

  .type-card {
    min-height: 96px;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 8px;
    padding: 13px;
  }

  .type-icon {
    width: 36px;
    height: 36px;
    border-radius: 11px;
    font-size: 14px;
  }

  .type-arrow {
    right: 11px;
    top: 22px;
    font-size: 18px;
    transform: none;
  }

  .type-card:hover .type-arrow {
    transform: translateX(2px);
  }
}
</style>
