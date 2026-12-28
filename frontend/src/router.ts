import { createRouter, createWebHistory } from "vue-router";
import { makeAuthGuard } from "./lib/auth";

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", redirect: "/admin/login" },
    {
      path: "/admin/login",
      name: "admin-login",
      component: () => import("./pages/admin/LoginPage.vue"),
      meta: { layout: "admin" },
    },
    {
      path: "/admin",
      component: () => import("./pages/admin/AdminLayout.vue"),
      meta: { requiresAuth: true, layout: "admin" },
      children: [
        { path: "", redirect: "/admin/checks" },
        {
          path: "config",
          name: "admin-config",
          component: () => import("./pages/admin/ConfigPage.vue"),
          meta: { requiresAuth: true },
        },
        {
          path: "checks",
          name: "admin-checks",
          component: () => import("./pages/admin/ChecksPage.vue"),
          meta: { requiresAuth: true },
        },
      ],
    },
    {
      path: "/p/:token",
      name: "portal-home",
      component: () => import("./pages/portal/PortalHome.vue"),
      meta: { layout: "portal" },
      props: true,
    },
    {
      path: "/p/:token/new",
      name: "check-new",
      component: () => import("./pages/portal/NewCheckPage.vue"),
      meta: { layout: "portal" },
      props: true,
    },
    {
      path: "/p/:token/checks/:id",
      name: "check-detail",
      component: () => import("./pages/portal/CheckPage.vue"),
      meta: { layout: "portal" },
      props: true,
    },
    {
      path: "/t/:ticketNo",
      name: "ticket-verify",
      component: () => import("./pages/portal/TicketVerify.vue"),
      meta: { layout: "portal" },
      props: true,
    },
    {
      path: "/:pathMatch(.*)*",
      name: "not-found",
      component: () => import("./pages/NotFound.vue"),
    },
  ],
});

router.beforeEach(makeAuthGuard());
