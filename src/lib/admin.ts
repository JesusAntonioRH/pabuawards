import { withBase } from "./paths";

export const ADMIN_TOKEN_KEY = "pabu-admin-token";
const loginPath = withBase("/admin/login");

export function adminToken() {
  return sessionStorage.getItem(ADMIN_TOKEN_KEY) ?? "";
}

export function setAdminToken(token: string) {
  sessionStorage.setItem(ADMIN_TOKEN_KEY, token);
}

export function clearAdminToken() {
  sessionStorage.removeItem(ADMIN_TOKEN_KEY);
}

export function adminHeaders(json = false) {
  const headers: Record<string, string> = {
    Authorization: `Bearer ${adminToken()}`,
  };
  if (json) headers["Content-Type"] = "application/json";
  return headers;
}

export function guardAdminPage() {
  if (!document.documentElement.hasAttribute("data-admin-gate")) return;
  if (!adminToken()) location.replace(loginPath);
}

export function logoutAdmin() {
  clearAdminToken();
  location.replace(loginPath);
}

export function bounceIfUnauthorized(response: Response) {
  if (response.status !== 401) return false;
  clearAdminToken();
  location.replace(loginPath);
  return true;
}
