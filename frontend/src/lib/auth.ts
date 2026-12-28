import { ref } from "vue";
import type { RouteLocationNormalized } from "vue-router";
import { api } from "../api/client";

export interface CurrentUser {
  id: number;
  username: string;
  company_id: number;
}

export const currentUser = ref<CurrentUser | null>(null);

let loaded = false;

export async function ensureUser(force = false): Promise<CurrentUser | null> {
  if (loaded && !force) {
    return currentUser.value;
  }
  try {
    currentUser.value = await api.get<CurrentUser>("/api/auth/me");
  } catch {
    currentUser.value = null;
  }
  loaded = true;
  return currentUser.value;
}

export async function login(username: string, password: string): Promise<CurrentUser> {
  const user = await api.post<CurrentUser>("/api/auth/login", { username, password });
  currentUser.value = user;
  loaded = true;
  return user;
}

export async function register(username: string, password: string): Promise<CurrentUser> {
  const user = await api.post<CurrentUser>("/api/auth/register", { username, password });
  currentUser.value = user;
  loaded = true;
  return user;
}

export async function logout(): Promise<void> {
  try {
    await api.post("/api/auth/logout");
  } finally {
    currentUser.value = null;
    loaded = true;
  }
}

export function resetAuthForTest(): void {
  loaded = false;
  currentUser.value = null;
}

export function makeAuthGuard(ensure: () => Promise<CurrentUser | null> = ensureUser) {
  return async (to: RouteLocationNormalized) => {
    if (!to.meta.requiresAuth) {
      return true;
    }
    const user = await ensure();
    if (user) {
      return true;
    }
    return { name: "admin-login", query: { redirect: to.fullPath } };
  };
}
