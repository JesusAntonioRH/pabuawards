export function withBase(path: string) {
  const base = import.meta.env.BASE_URL || "/";
  if (!path.startsWith("/")) return path;
  if (path === "/") return base;
  return `${base.replace(/\/$/, "")}${path}`;
}
