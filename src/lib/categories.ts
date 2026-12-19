import { categories as catalog, type Category } from "../data/event";

export const apiBase =
  import.meta.env.PUBLIC_API_URL ?? "https://96zngvywr7.execute-api.us-east-1.amazonaws.com";

const order = [
  "mejor-clip",
  "clip-mas-gracioso",
  "mejor-manqueada",
  "pabs-fuera-de-contexto",
  "mejor-interaccion",
  "mejor-referencia",
  "mejor-ban",
  "racha-mas-larga",
  "mejor-evento",
  "mas-ricachon",
  "buen-samaritano",
  "asesino-del-azar",
  "mas-castroso",
  "first-del-chat",
];

const surpriseSlugs = new Set([
  "mejor-referencia",
  "mejor-ban",
  "racha-mas-larga",
  "mas-castroso",
  "first-del-chat",
  "asesino-del-azar",
]);

function sortCategories(categories: Category[]) {
  return [...categories].sort((a, b) => {
    const left = order.indexOf(a.slug);
    const right = order.indexOf(b.slug);
    return (left === -1 ? 99 : left) - (right === -1 ? 99 : right);
  });
}

export async function loadCategories(options?: { all?: boolean }): Promise<Category[]> {
  const includeSurprise = Boolean(options?.all);
  try {
    const response = await fetch(`${apiBase}/categories${includeSurprise ? "?all=1" : ""}`);
    if (!response.ok) throw new Error("categories");
    const data = await response.json();
    if (!Array.isArray(data.categories) || data.categories.length === 0) throw new Error("empty");

    const mapped = data.categories
      .filter((item: { slug?: string }) => item.slug && item.slug !== "vip-del-ano")
      .map((item: Partial<Category> & { slug?: string }) => {
        const slug = item.slug ?? "";
        const surprise = Boolean(item.surprise) || surpriseSlugs.has(slug);
        return {
          id: slug,
          name: item.name ?? "",
          slug,
          description: item.description ?? "",
          icon: item.icon ?? "★",
          kind: item.kind === "text" ? "text" : "clip",
          votingOpen: surprise ? false : Boolean(item.votingOpen),
          surprise,
          nominationCount: 0,
        } satisfies Category;
      });

    const visible = includeSurprise ? mapped : mapped.filter((category: Category) => !category.surprise);
    return sortCategories(visible);
  } catch {
    const fallback = catalog.filter((category) => includeSurprise || !category.surprise);
    return sortCategories(fallback);
  }
}
