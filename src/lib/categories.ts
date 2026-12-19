import { categories as mockCategories, type Category } from "../data/mock";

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
  "vip-del-ano",
  "mejor-evento",
  "mas-ricachon",
  "buen-samaritano",
  "asesino-del-azar",
  "mas-castroso",
  "first-del-chat",
];

export async function loadCategories(): Promise<Category[]> {
  try {
    const response = await fetch(`${apiBase}/categories`);
    if (!response.ok) return mockCategories;
    const data = await response.json();
    if (!Array.isArray(data.categories) || data.categories.length === 0) return mockCategories;

    return data.categories
      .map((item: Partial<Category> & { slug?: string }) => ({
        id: item.slug ?? "",
        name: item.name ?? "",
        slug: item.slug ?? "",
        description: item.description ?? "",
        icon: item.icon ?? "★",
        kind: item.kind === "text" ? "text" : "clip",
        votingOpen: Boolean(item.votingOpen),
        nominationCount: 0,
      }))
      .sort((a: Category, b: Category) => {
        const left = order.indexOf(a.slug);
        const right = order.indexOf(b.slug);
        return (left === -1 ? 99 : left) - (right === -1 ? 99 : right);
      });
  } catch {
    return mockCategories;
  }
}
