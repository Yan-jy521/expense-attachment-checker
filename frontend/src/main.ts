import { createApp } from "vue";
import App from "./App.vue";
import { router } from "./router";
import "vant/lib/index.css";
import "element-plus/dist/index.css";
import "./styles.css";

createApp(App).use(router).mount("#app");
