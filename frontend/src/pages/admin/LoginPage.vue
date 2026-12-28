<template>
  <div class="admin-login">
    <div class="login-shell">
      <aside class="hero">
        <div class="hero-brand">
          <span class="mark">材</span>
          <span class="name">
            <b>材料齐</b>
            <small>报销附件自查</small>
          </span>
          <span class="hero-badge">财务工作台</span>
        </div>
        <p class="hero-kicker">SUBMIT ONCE · GET IT RIGHT</p>
        <h1>让每一张报销单<br /><em>一次就过</em></h1>
        <p class="hero-sub">员工提交前照着清单备齐材料，财务核验时少翻一遍附件。</p>
        <ul class="hero-points">
          <li><span>01</span><div><b>材料清单可配置</b><small>按公司费用标准逐类维护</small></div></li>
          <li><span>02</span><div><b>缺什么立即知道</b><small>份数与标准超限同步提示</small></div></li>
          <li><span>03</span><div><b>凭条随单提交</b><small>财务凭票号快速核验</small></div></li>
        </ul>
        <p class="hero-foot">报销附件自查 · 内部工具</p>
      </aside>

      <section class="panel">
        <span class="panel-badge"><i />{{ mode === "login" ? "安全登录" : "新账号注册" }}</span>
        <div class="panel-head">
          <h2>{{ mode === "login" ? "财务登录" : "注册财务账号" }}</h2>
          <p>{{ mode === "login" ? "登录后查看员工自查记录与单据" : "创建账号后即可登录财务工作台" }}</p>
        </div>
        <form @submit.prevent="submit">
          <label class="field">
            <span>用户名</span>
            <input
              v-model="username"
              data-field="username"
              autocomplete="username"
              placeholder="例如 demo"
            />
          </label>
          <label class="field">
            <span>密码</span>
            <div class="password-field">
              <input
                v-model="password"
                data-field="password"
                :type="showPassword ? 'text' : 'password'"
                :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
                :placeholder="mode === 'login' ? '请输入密码' : '至少 6 位'"
              />
              <button
                type="button"
                class="password-toggle"
                :aria-label="showPassword ? '隐藏密码' : '显示密码'"
                @click="showPassword = !showPassword"
              >
                <svg v-if="!showPassword" viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M3.5 12s3.1-5 8.5-5 8.5 5 8.5 5-3.1 5-8.5 5-8.5-5-8.5-5Z" />
                  <circle cx="12" cy="12" r="2.3" />
                </svg>
                <svg v-else viewBox="0 0 24 24" aria-hidden="true">
                  <path d="m4 4 16 16M9.8 7.4A8.5 8.5 0 0 1 12 7c5.4 0 8.5 5 8.5 5a13 13 0 0 1-2.5 2.8M6.6 8.2A13.4 13.4 0 0 0 3.5 12s3.1 5 8.5 5c1 0 1.9-.2 2.7-.5" />
                </svg>
              </button>
            </div>
          </label>
          <label v-if="mode === 'register'" class="field">
            <span>确认密码</span>
            <input
              v-model="confirmPassword"
              data-field="confirm-password"
              :type="showPassword ? 'text' : 'password'"
              autocomplete="new-password"
              placeholder="请再次输入密码"
            />
          </label>
          <p v-if="error" class="error" role="alert"><span>!</span>{{ error }}</p>
          <button
            type="button"
            class="btn btn-primary submit"
            :data-field="mode === 'login' ? 'submit' : 'register'"
            :disabled="busy"
            @click="submit"
          >
            {{ busy ? (mode === "login" ? "登录中…" : "注册中…") : mode === "login" ? "登录" : "注册并登录" }}
          </button>
        </form>
        <p class="auth-switch">
          <template v-if="mode === 'login'">
            没有账号？
            <button type="button" data-field="show-register" @click="switchMode('register')">
              立即注册
            </button>
          </template>
          <template v-else>
            已有账号？
            <button type="button" data-field="show-login" @click="switchMode('login')">
              返回登录
            </button>
          </template>
        </p>
        <p class="tip">
          {{
            mode === "login"
              ? "首次使用请点击「立即注册」；忘记密码请联系管理员重置。"
              : "注册成功后自动登录；用户名创建后不可修改。"
          }}
        </p>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";
import { login, register } from "../../lib/auth";

const router = useRouter();
const username = ref("");
const password = ref("");
const confirmPassword = ref("");
const error = ref("");
const busy = ref(false);
const showPassword = ref(false);
const mode = ref<"login" | "register">("login");

function switchMode(next: "login" | "register"): void {
  mode.value = next;
  error.value = "";
  password.value = "";
  confirmPassword.value = "";
}

async function submit(): Promise<void> {
  error.value = "";
  if (!username.value.trim() || !password.value) {
    error.value = "请输入用户名和密码";
    return;
  }
  if (mode.value === "register") {
    if (password.value.length < 6) {
      error.value = "密码至少 6 位";
      return;
    }
    if (password.value !== confirmPassword.value) {
      error.value = "两次输入的密码不一致";
      return;
    }
  }
  busy.value = true;
  try {
    if (mode.value === "login") {
      await login(username.value.trim(), password.value);
    } else {
      await register(username.value.trim(), password.value);
    }
    await router.push("/admin/checks");
  } catch (err) {
    error.value =
      err instanceof Error ? err.message : mode.value === "login" ? "登录失败" : "注册失败";
  } finally {
    busy.value = false;
  }
}
</script>

<style scoped>
.admin-login {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 32px 20px;
  background:
    radial-gradient(900px 500px at 8% -10%, #e6ecff 0%, transparent 60%),
    radial-gradient(700px 420px at 100% 110%, #eaf6ff 0%, transparent 55%),
    var(--bg);
}

.login-shell {
  width: min(960px, 100%);
  display: grid;
  grid-template-columns: 1.05fr 0.95fr;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 22px;
  box-shadow: 0 24px 60px -32px rgb(16 24 40 / 35%);
  overflow: hidden;
}

.hero {
  padding: 44px 40px;
  background:
    radial-gradient(420px 260px at 80% 110%, rgb(255 255 255 / 14%) 0%, transparent 60%),
    linear-gradient(150deg, #2c53d8 0%, #2f5bea 45%, #5b7cf4 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
}

.hero-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.mark {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: rgb(255 255 255 / 18%);
  font-size: 15px;
}

.hero h1 {
  margin: 34px 0 12px;
  font-size: 30px;
  line-height: 1.3;
  letter-spacing: 1px;
}

.hero-sub {
  margin: 0 0 26px;
  font-size: 14px;
  color: rgb(255 255 255 / 82%);
}

.hero-points {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-size: 13px;
  color: rgb(255 255 255 / 92%);
}

.hero-points li {
  display: flex;
  align-items: center;
  gap: 8px;
}

.hero-points span {
  width: 18px;
  height: 18px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: rgb(255 255 255 / 20%);
  font-size: 11px;
}

.hero-foot {
  margin: auto 0 0;
  padding-top: 28px;
  font-size: 11px;
  letter-spacing: 0.6px;
  color: rgb(255 255 255 / 55%);
}

.panel {
  padding: 44px 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.panel-head h2 {
  margin: 0 0 6px;
  font-size: 22px;
  letter-spacing: 0.4px;
}

.panel-head p {
  margin: 0 0 26px;
  color: var(--ink-3);
  font-size: 13px;
}

.field {
  margin-bottom: 16px;
}

.field span {
  font-size: 13px;
  color: var(--ink-2);
}

.field input {
  height: 42px;
}

.error {
  margin: 0 0 12px;
  color: var(--danger);
  font-size: 13px;
}

.submit {
  width: 100%;
  height: 44px;
  margin-top: 6px;
  font-size: 15px;
}

.tip {
  margin: 18px 0 0;
  font-size: 12px;
  color: var(--ink-3);
  text-align: center;
}

.auth-switch {
  margin: 18px 0 0;
  font-size: 12px;
  color: var(--ink-3);
  text-align: center;
}

.auth-switch button {
  margin: 0;
  padding: 0;
  border: none;
  background: transparent;
  color: var(--brand);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.auth-switch button:hover {
  text-decoration: underline;
}

@media (max-width: 760px) {
  .login-shell {
    grid-template-columns: 1fr;
  }

  .hero {
    padding: 28px 24px;
  }

  .hero h1 {
    margin-top: 18px;
    font-size: 24px;
  }

  .hero-points,
  .hero-foot {
    display: none;
  }

  .panel {
    padding: 28px 24px 32px;
  }
}

/* Refined sign-in experience */
.admin-login {
  padding: 40px 24px;
  background:
    radial-gradient(780px 480px at 4% -8%, rgb(47 91 234 / 14%) 0%, transparent 62%),
    radial-gradient(640px 430px at 104% 108%, rgb(89 207 156 / 10%) 0%, transparent 58%),
    linear-gradient(145deg, #f4f7ff 0%, #f8fafc 48%, #f4f8f6 100%);
}

.login-shell {
  width: min(1020px, 100%);
  grid-template-columns: 1.08fr 0.92fr;
  border-color: rgb(217 224 237 / 85%);
  border-radius: 26px;
  box-shadow:
    0 35px 80px -45px rgb(16 24 40 / 42%),
    0 1px 0 rgb(255 255 255 / 80%) inset;
}

.hero {
  position: relative;
  overflow: hidden;
  padding: 42px 44px;
  background:
    radial-gradient(440px 300px at 88% 108%, rgb(156 184 255 / 20%) 0%, transparent 66%),
    radial-gradient(260px 200px at 4% 4%, rgb(255 255 255 / 9%) 0%, transparent 70%),
    linear-gradient(145deg, #17389c 0%, #2b55dc 48%, #6588f5 100%);
}

.hero::after {
  content: "";
  position: absolute;
  width: 250px;
  height: 250px;
  right: -132px;
  bottom: -140px;
  border: 1px solid rgb(255 255 255 / 13%);
  border-radius: 50%;
  box-shadow:
    0 0 0 36px rgb(255 255 255 / 3%),
    0 0 0 76px rgb(255 255 255 / 2%);
}

.hero-brand {
  position: relative;
  z-index: 1;
  gap: 9px;
}

.hero-brand .mark {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: rgb(255 255 255 / 94%);
  color: var(--brand);
  font-weight: 800;
  box-shadow: 0 8px 20px -10px rgb(0 0 0 / 55%);
}

.hero-brand .name {
  display: flex;
  flex-direction: column;
  line-height: 1.15;
}

.hero-brand .name b {
  font-size: 14px;
  font-weight: 700;
}

.hero-brand .name small {
  color: rgb(255 255 255 / 56%);
  font-size: 9px;
  font-weight: 400;
  letter-spacing: 0.3px;
}

.hero-badge {
  margin-left: auto;
  padding: 4px 9px;
  border: 1px solid rgb(255 255 255 / 16%);
  border-radius: 999px;
  background: rgb(255 255 255 / 8%);
  color: rgb(255 255 255 / 64%);
  font-size: 9px;
  font-weight: 500;
  letter-spacing: 0.5px;
}

.hero-kicker {
  position: relative;
  z-index: 1;
  margin: 48px 0 8px;
  color: rgb(255 255 255 / 45%);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 1.8px;
}

.hero h1 {
  position: relative;
  z-index: 1;
  margin: 0 0 14px;
  font-size: clamp(30px, 3.5vw, 38px);
  line-height: 1.28;
  letter-spacing: -0.4px;
}

.hero h1 em {
  color: #cfe0ff;
  font-style: normal;
}

.hero-sub {
  position: relative;
  z-index: 1;
  max-width: 370px;
  margin-bottom: 30px;
  color: rgb(255 255 255 / 70%);
  line-height: 1.7;
}

.hero-points {
  position: relative;
  z-index: 1;
  gap: 10px;
}

.hero-points li {
  align-items: flex-start;
  gap: 10px;
  padding: 10px 11px;
  border: 1px solid rgb(255 255 255 / 10%);
  border-radius: 10px;
  background: rgb(255 255 255 / 5%);
}

.hero-points li > span {
  width: 24px;
  height: 24px;
  border: 1px solid rgb(255 255 255 / 13%);
  border-radius: 7px;
  background: rgb(255 255 255 / 9%);
  color: rgb(255 255 255 / 66%);
  font-size: 8px;
  font-weight: 650;
}

.hero-points li > div {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
}

.hero-points b {
  color: rgb(255 255 255 / 92%);
  font-size: 11px;
  font-weight: 600;
}

.hero-points small {
  margin-top: 2px;
  color: rgb(255 255 255 / 48%);
  font-size: 9px;
}

.hero-foot {
  position: relative;
  z-index: 1;
  padding-top: 24px;
}

.panel {
  position: relative;
  padding: 46px 44px;
  background:
    radial-gradient(260px 220px at 100% 0%, rgb(47 91 234 / 5%), transparent 70%),
    #fff;
}

.panel-badge {
  align-self: flex-start;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 25px;
  padding: 4px 9px;
  border: 1px solid #dfeadf;
  border-radius: 999px;
  background: #f9fdfa;
  color: #46745d;
  font-size: 9px;
  font-weight: 550;
}

.panel-badge i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--success);
}

.panel-head h2 {
  font-size: 25px;
  letter-spacing: -0.4px;
}

.panel-head p {
  margin-bottom: 28px;
  line-height: 1.6;
}

.field {
  margin-bottom: 17px;
}

.field > span {
  display: block;
  margin-bottom: 7px;
  color: var(--ink-2);
  font-size: 11px;
  font-weight: 550;
}

.field input {
  height: 44px;
  border-color: #dfe4ec;
  background: #fbfcfe;
}

.field input:focus {
  background: #fff;
}

.password-field {
  position: relative;
}

.password-field input {
  width: 100%;
  padding-right: 44px;
}

.password-toggle {
  position: absolute;
  top: 50%;
  right: 7px;
  width: 31px;
  height: 31px;
  padding: 0;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: var(--ink-3);
  cursor: pointer;
  transform: translateY(-50%);
}

.password-toggle:hover {
  background: var(--brand-050);
  color: var(--brand);
}

.password-toggle svg {
  width: 16px;
  height: 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.error {
  display: flex;
  align-items: center;
  gap: 7px;
  padding: 9px 10px;
  border: 1px solid #f7d3cf;
  border-radius: 9px;
  background: var(--danger-bg);
  line-height: 1.45;
}

.error > span {
  width: 17px;
  height: 17px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--danger);
  color: #fff;
  font-size: 9px;
  font-weight: 800;
}

.submit {
  height: 46px;
  margin-top: 8px;
  border-radius: 10px;
  font-size: 14px;
}

.tip {
  margin-top: 20px;
  line-height: 1.55;
}

@media (max-width: 860px) {
  .login-shell {
    grid-template-columns: 1fr;
    max-width: 520px;
  }

  .hero {
    padding: 27px 27px 25px;
  }

  .hero-kicker {
    margin-top: 25px;
  }

  .hero h1 {
    margin-bottom: 7px;
    font-size: 26px;
  }

  .hero-sub {
    margin-bottom: 0;
    font-size: 12px;
  }

  .hero-points,
  .hero-foot {
    display: none;
  }

  .panel {
    padding: 27px 27px 32px;
  }

  .panel-badge {
    margin-bottom: 17px;
  }

  .panel-head h2 {
    font-size: 22px;
  }

  .panel-head p {
    margin-bottom: 22px;
  }
}

@media (max-width: 520px) {
  .admin-login {
    display: block;
    min-height: 100vh;
    padding: 0;
  }

  .login-shell {
    width: 100%;
    min-height: 100vh;
    border: none;
    border-radius: 0;
    box-shadow: none;
  }

  .hero {
    padding: 24px 21px 22px;
  }

  .hero h1 {
    font-size: 23px;
  }

  .hero-sub {
    max-width: 300px;
  }

  .panel {
    padding: 26px 21px 34px;
  }
}
</style>
