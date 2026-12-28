<template>
  <div class="admin-shell">
    <aside class="side">
      <div class="brand">
        <div class="brand-mark">材</div>
        <div class="brand-text">
          <strong>材料齐</strong>
          <span>财务工作台</span>
        </div>
      </div>

      <p class="nav-label">工作台</p>
      <nav class="nav">
        <RouterLink to="/admin/checks" class="nav-item" active-class="active">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="3.5" y="4.5" width="17" height="15" rx="3" />
            <path d="M3.5 9.5h17M8.5 4.5v-1M15.5 4.5v-1M8 14h4" />
          </svg>
          <span>单据记录</span>
        </RouterLink>
        <RouterLink to="/admin/config" class="nav-item" active-class="active">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 7h10M18 7h2M4 12h4M12 12h8M4 17h13M20 17h0" />
            <circle cx="16" cy="7" r="2" />
            <circle cx="10" cy="12" r="2" />
            <circle cx="18" cy="17" r="2" />
          </svg>
          <span>规则配置</span>
        </RouterLink>
      </nav>

      <div class="side-tip">
        <span class="tip-icon">✦</span>
        <div>
          <span class="tip-kicker">提效提示</span>
          <b>少翻一遍附件</b>
          <p>优先查看有材料缩略图的单据，核验更快。</p>
        </div>
      </div>

      <div class="side-foot">
        <div class="avatar">{{ username.slice(0, 1).toUpperCase() }}</div>
        <div class="user-block">
          <span class="user-name">{{ username }}</span>
          <span class="user-role">财务</span>
        </div>
        <button type="button" class="logout" data-field="logout" @click="onLogout">退出</button>
      </div>
    </aside>

    <main class="main">
      <div class="main-inner">
        <router-view />
      </div>
    </main>

    <nav class="mobile-nav" aria-label="移动端主导航">
      <RouterLink to="/admin/checks" class="mobile-nav-item" active-class="active">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <rect x="3.5" y="4.5" width="17" height="15" rx="3" />
          <path d="M3.5 9.5h17M8 14h4" />
        </svg>
        <span>单据记录</span>
      </RouterLink>
      <RouterLink to="/admin/config" class="mobile-nav-item" active-class="active">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M4 7h10M18 7h2M4 12h4M12 12h8M4 17h13M20 17h0" />
          <circle cx="16" cy="7" r="2" />
          <circle cx="10" cy="12" r="2" />
          <circle cx="18" cy="17" r="2" />
        </svg>
        <span>规则配置</span>
      </RouterLink>
    </nav>
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useRouter } from "vue-router";
import { currentUser, logout } from "../../lib/auth";

const router = useRouter();
const username = computed(() => currentUser.value?.username ?? "未登录");

async function onLogout(): Promise<void> {
  await logout();
  await router.push("/admin/login");
}
</script>

<style scoped>
.admin-shell {
  display: flex;
  min-height: 100vh;
  background:
    radial-gradient(820px 440px at 0% -10%, rgb(47 91 234 / 7%) 0%, transparent 62%),
    var(--bg);
}

.side {
  width: 244px;
  flex: none;
  background: rgb(255 255 255 / 94%);
  backdrop-filter: blur(14px);
  border-right: 1px solid var(--line);
  display: flex;
  flex-direction: column;
  padding: 20px 16px 16px;
  position: sticky;
  top: 0;
  height: 100vh;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 5px 8px 25px;
}

.brand-mark {
  width: 40px;
  height: 40px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 13px;
  background:
    radial-gradient(20px 16px at 75% 12%, rgb(255 255 255 / 22%), transparent 70%),
    linear-gradient(135deg, #2349c6, #4e76f2);
  color: #fff;
  font-size: 18px;
  font-weight: 700;
  box-shadow: 0 8px 18px -8px rgb(47 91 234 / 65%);
}

.brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}

.brand-text strong {
  font-size: 17px;
  letter-spacing: 0.4px;
}

.brand-text span {
  font-size: 11px;
  color: var(--ink-3);
}

.nav-label {
  margin: 0 11px 7px;
  color: #b1b8c4;
  font-size: 9px;
  font-weight: 650;
  letter-spacing: 1.3px;
}

.nav {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 43px;
  padding: 10px 12px;
  border-radius: 11px;
  color: var(--ink-2);
  text-decoration: none;
  font-size: 14px;
  position: relative;
  transition:
    background 0.15s ease,
    color 0.15s ease,
    transform 0.15s ease;
}

.nav-item svg {
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
  opacity: 0.85;
}

.nav-item:hover {
  background: #f7f8fc;
  color: var(--ink);
  transform: translateX(2px);
}

.nav-item.active {
  background: linear-gradient(90deg, #edf2ff 0%, #f4f7ff 100%);
  color: var(--brand-600);
  font-weight: 600;
}

.nav-item.active::before {
  content: "";
  position: absolute;
  left: -14px;
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--brand);
}

.side-tip {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin: auto 2px 14px;
  padding: 13px 12px;
  border: 1px solid #dfe6fb;
  border-radius: 12px;
  background:
    radial-gradient(110px 80px at 100% 0%, rgb(126 156 255 / 14%), transparent 70%),
    #f7f9ff;
}

.tip-icon {
  width: 24px;
  height: 24px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: var(--brand-050);
  color: var(--brand);
  font-size: 11px;
}

.side-tip b {
  color: var(--ink-2);
  font-size: 11px;
  font-weight: 650;
}

.side-tip p {
  margin: 2px 0 0;
  color: var(--ink-3);
  font-size: 9px;
  line-height: 1.55;
}

.side-foot {
  padding: 12px 8px 0;
  border-top: 1px solid var(--line-soft);
  display: flex;
  align-items: center;
  gap: 10px;
}

.avatar {
  width: 34px;
  height: 34px;
  flex: none;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #e9efff, #f4f7ff);
  color: var(--brand-600);
  font-size: 13px;
  font-weight: 600;
}

.user-block {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
  min-width: 0;
}

.user-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 11px;
  color: var(--ink-3);
}

.logout {
  margin-left: auto;
  border: none;
  background: none;
  color: var(--ink-3);
  font-size: 12px;
  cursor: pointer;
  padding: 5px;
  border-radius: 6px;
}

.logout:hover {
  color: var(--danger);
  background: var(--danger-bg);
}

.main {
  flex: 1;
  min-width: 0;
}

.main-inner {
  max-width: 1220px;
  margin: 0 auto;
  padding: 32px 34px 52px;
}

.mobile-nav {
  display: none;
}

@media (max-width: 960px) {
  .admin-shell {
    flex-direction: column;
  }

  .side {
    width: 100%;
    height: auto;
    position: sticky;
    top: 0;
    z-index: 30;
    flex-direction: row;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    border-right: none;
    border-bottom: 1px solid var(--line);
    background: rgb(255 255 255 / 92%);
    backdrop-filter: blur(14px);
  }

  .brand {
    padding: 0;
  }

  .brand-mark {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    font-size: 15px;
  }

  .brand-text strong {
    font-size: 15px;
  }

  .brand-text span {
    display: none;
  }

  .nav,
  .nav-label,
  .side-tip {
    display: none;
  }

  .side-foot {
    margin-left: auto;
    margin-top: 0;
    border-top: none;
    padding: 0;
  }

  .user-block {
    display: none;
  }

  .main-inner {
    padding: 20px 16px 96px;
  }

  .mobile-nav {
    position: fixed;
    left: 12px;
    right: 12px;
    bottom: max(10px, env(safe-area-inset-bottom));
    z-index: 40;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5px;
    max-width: 390px;
    margin: 0 auto;
    padding: 6px;
    border: 1px solid rgb(228 231 236 / 92%);
    border-radius: 16px;
    background: rgb(255 255 255 / 94%);
    box-shadow: 0 18px 42px -20px rgb(16 24 40 / 38%);
    backdrop-filter: blur(16px);
  }

  .mobile-nav-item {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    min-height: 46px;
    border-radius: 11px;
    color: var(--ink-3);
    text-decoration: none;
    font-size: 12px;
    font-weight: 550;
  }

  .mobile-nav-item svg {
    width: 18px;
    height: 18px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.7;
    stroke-linecap: round;
    stroke-linejoin: round;
  }

  .mobile-nav-item.active {
    background: var(--brand-050);
    color: var(--brand-600);
    font-weight: 650;
  }
}

/* Rich indigo workspace theme */
.admin-shell {
  background:
    radial-gradient(780px 460px at 4% -12%, rgb(60 102 238 / 13%) 0%, transparent 64%),
    radial-gradient(640px 420px at 100% 8%, rgb(105 140 255 / 8%) 0%, transparent 58%),
    linear-gradient(180deg, #f5f7fc 0%, #f3f6fb 100%);
}

.side {
  overflow: hidden;
  width: 252px;
  background:
    radial-gradient(260px 230px at 100% 0%, rgb(104 143 255 / 22%) 0%, transparent 70%),
    radial-gradient(220px 220px at 0% 100%, rgb(71 110 235 / 18%) 0%, transparent 72%),
    linear-gradient(180deg, #122154 0%, #172b6d 48%, #14245c 100%);
  border-right: 1px solid rgb(166 186 255 / 10%);
  box-shadow: 18px 0 42px -34px rgb(11 23 63 / 55%);
}

.side::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0.18;
  background-image: radial-gradient(rgb(255 255 255 / 22%) 0.7px, transparent 0.7px);
  background-size: 18px 18px;
  mask-image: linear-gradient(to bottom, #000, transparent 66%);
  pointer-events: none;
}

.side > * {
  position: relative;
  z-index: 1;
}

.brand {
  gap: 11px;
  padding-bottom: 27px;
}

.brand-mark {
  width: 42px;
  height: 42px;
  border-radius: 13px;
  background:
    radial-gradient(20px 16px at 75% 12%, rgb(255 255 255 / 90%), transparent 70%),
    linear-gradient(135deg, #ffffff, #dce7ff);
  color: #2148bd;
  font-size: 19px;
  box-shadow:
    0 12px 24px -12px rgb(0 0 0 / 65%),
    0 1px 0 rgb(255 255 255 / 90%) inset;
}

.brand-text strong {
  color: #fff;
  font-size: 18px;
  letter-spacing: 0.6px;
}

.brand-text span {
  color: rgb(220 229 255 / 52%);
  font-size: 10px;
  letter-spacing: 0.8px;
}

.nav-label {
  margin-bottom: 9px;
  color: rgb(207 220 255 / 36%);
  font-size: 9px;
  letter-spacing: 1.6px;
}

.nav {
  gap: 7px;
}

.nav-item {
  min-height: 46px;
  padding: 10px 13px;
  border: 1px solid transparent;
  border-radius: 12px;
  color: rgb(229 235 255 / 66%);
  font-size: 13px;
}

.nav-item svg {
  width: 19px;
  height: 19px;
  opacity: 0.74;
}

.nav-item:hover {
  transform: none;
  border-color: rgb(166 187 255 / 10%);
  background: rgb(255 255 255 / 6%);
  color: #fff;
}

.nav-item.active {
  border-color: rgb(164 185 255 / 22%);
  background:
    linear-gradient(90deg, rgb(105 142 255 / 33%) 0%, rgb(95 129 246 / 12%) 100%);
  color: #fff;
  box-shadow:
    0 10px 22px -18px rgb(0 0 0 / 65%),
    0 1px 0 rgb(255 255 255 / 8%) inset;
}

.nav-item.active svg {
  color: #b9ccff;
  opacity: 1;
}

.nav-item.active::before {
  left: -16px;
  top: 9px;
  bottom: 9px;
  width: 3px;
  background: linear-gradient(180deg, #b5c9ff, #6691ff);
  box-shadow: 0 0 14px rgb(119 155 255 / 85%);
}

.side-tip {
  margin: auto 1px 15px;
  padding: 14px 13px;
  border-color: rgb(173 193 255 / 12%);
  background:
    radial-gradient(120px 90px at 100% 0%, rgb(129 160 255 / 20%), transparent 72%),
    rgb(255 255 255 / 6%);
  box-shadow: 0 14px 28px -24px rgb(0 0 0 / 70%);
}

.tip-icon {
  width: 27px;
  height: 27px;
  border: 1px solid rgb(177 197 255 / 14%);
  background: rgb(134 164 255 / 16%);
  color: #d2ddff;
}

.tip-kicker {
  display: block;
  margin-bottom: 2px;
  color: rgb(192 209 255 / 46%);
  font-size: 8px;
  font-weight: 650;
  letter-spacing: 0.8px;
}

.side-tip b {
  color: rgb(255 255 255 / 92%);
  font-size: 11px;
}

.side-tip p {
  color: rgb(223 231 255 / 46%);
  font-size: 9px;
}

.side-foot {
  padding: 13px 8px 0;
  border-top-color: rgb(196 211 255 / 10%);
}

.avatar {
  border: 1px solid rgb(181 199 255 / 18%);
  background: linear-gradient(135deg, rgb(126 158 255 / 28%), rgb(255 255 255 / 8%));
  color: #e8edff;
}

.user-name {
  color: #fff;
}

.user-role {
  color: rgb(212 222 255 / 44%);
}

.logout {
  color: rgb(219 228 255 / 48%);
}

.logout:hover {
  background: rgb(255 116 116 / 14%);
  color: #ffc1c1;
}

.main-inner {
  max-width: 1260px;
  padding: 30px 34px 56px;
}

@media (max-width: 960px) {
  .side {
    width: 100%;
    height: auto;
    padding: 10px 14px;
    border-bottom-color: rgb(175 194 255 / 11%);
    background:
      radial-gradient(180px 80px at 100% 0%, rgb(112 148 255 / 24%), transparent 76%),
      linear-gradient(110deg, #122155 0%, #1a337f 100%);
    box-shadow: 0 12px 30px -24px rgb(11 23 63 / 60%);
  }

  .side::before {
    display: none;
  }

  .brand-mark {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    font-size: 15px;
  }

  .brand-text strong {
    font-size: 15px;
  }

  .logout {
    padding: 6px 8px;
  }

  .main-inner {
    padding: 18px 16px 98px;
  }

  .mobile-nav {
    border-color: rgb(223 229 242 / 94%);
    box-shadow:
      0 20px 46px -18px rgb(21 38 95 / 38%),
      0 1px 0 rgb(255 255 255 / 90%) inset;
  }

  .mobile-nav-item.active {
    background: linear-gradient(135deg, #edf2ff 0%, #e5ecff 100%);
    color: #2449c9;
  }
}
</style>
