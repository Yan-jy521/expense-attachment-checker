<template>
  <div class="page not-found">
    <div class="not-found-card">
      <div class="brand-mark">材</div>
      <span class="code">404</span>
      <h1>这个页面不存在</h1>
      <p>链接可能不完整，或页面已经被移动。</p>
      <router-link to="/admin/login" class="btn btn-primary">返回首页</router-link>
    </div>
  </div>
</template>

<style scoped>
.not-found {
  display: grid;
  place-items: center;
  padding: 24px;
  background:
    radial-gradient(640px 380px at 50% 20%, rgb(47 91 234 / 12%), transparent 70%),
    var(--bg);
}

.not-found-card {
  width: min(420px, 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 38px 28px;
  border: 1px solid var(--line);
  border-radius: 20px;
  background: rgb(255 255 255 / 94%);
  box-shadow: var(--shadow-lg);
  text-align: center;
}

.brand-mark {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  background: linear-gradient(135deg, var(--brand), #6f8ff0);
  color: #fff;
  font-size: 17px;
  font-weight: 750;
  box-shadow: 0 8px 18px -8px rgb(47 91 234 / 65%);
}

.code {
  margin-top: 24px;
  color: #d6ddea;
  font-family: var(--font-mono);
  font-size: 56px;
  font-weight: 800;
  line-height: 1;
  letter-spacing: -3px;
}

h1 {
  margin: 10px 0 5px;
  font-size: 20px;
  letter-spacing: -0.3px;
}

p {
  margin: 0 0 22px;
  color: var(--ink-3);
  font-size: 12px;
}

.btn {
  min-width: 120px;
  text-decoration: none;
}
</style>
