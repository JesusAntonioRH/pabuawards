export type ClipType = "twitch" | "youtube";
export type CategoryKind = "clip" | "text";
export type NominationKind = "clip" | "text";
export type ClipVaultStatus = "inbox" | "shortlist" | "rejected" | "nominated";

export type Category = {
  id: string;
  name: string;
  slug: string;
  description: string;
  icon: string;
  kind: CategoryKind;
  votingOpen: boolean;
  nominationCount: number;
};

export type Nomination = {
  id: string;
  categorySlug: string;
  kind: NominationKind;
  title: string;
  description: string;
  /** Solo para nominaciones tipo clip */
  clipUrl?: string;
  clipType?: ClipType;
  /** Persona / sujeto de la nominación de texto */
  subject?: string;
  votes: number;
  approved: boolean;
};

/** Clips importados del canal (staging antes de nominar) */
export type VaultClip = {
  id: string;
  title: string;
  clipUrl: string;
  thumbnailUrl?: string;
  createdAt: string;
  viewCount: number;
  creatorName: string;
  suggestedCategorySlug?: string;
  status: ClipVaultStatus;
  notes?: string;
};

export const eventMeta = {
  name: "Pabu Awards",
  year: "2026",
  tagline: "La noche de oro de la comunidad",
  streamer: "PaburoX",
  twitchLogin: "paburox",
  socials: {
    twitch: "https://twitch.tv/PaburoX",
    instagram: "https://instagram.com/Elpabstraps",
    twitter: "https://twitter.com/Elpabstraps",
    youtube: "https://youtube.com/@Pabstraps",
  },
};

export const categories: Category[] = [
  {
    id: "1",
    name: "Mejor clip",
    slug: "mejor-clip",
    description: "El clip que se queda con el año.",
    icon: "★",
    kind: "clip",
    votingOpen: true,
    nominationCount: 4,
  },
  {
    id: "2",
    name: "Clip más gracioso",
    slug: "clip-mas-gracioso",
    description: "El que más hizo reír al chat.",
    icon: "✦",
    kind: "clip",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "3",
    name: "Mejor manqueada del Paburito",
    slug: "mejor-manqueada",
    description: "El fail del stream que todavía duele.",
    icon: "☠",
    kind: "clip",
    votingOpen: true,
    nominationCount: 3,
  },
  {
    id: "4",
    name: "Mejor Pabs fuera de contexto",
    slug: "pabs-fuera-de-contexto",
    description: "Un clip de Pabu que, sin contexto, es otra cosa.",
    icon: "⚡",
    kind: "clip",
    votingOpen: true,
    nominationCount: 3,
  },
  {
    id: "5",
    name: "Mejor interacción con el chat",
    slug: "mejor-interaccion",
    description: "Cuando el chat y el stream se pusieron de acuerdo.",
    icon: "♥",
    kind: "clip",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "6",
    name: "Mejor Referencia",
    slug: "mejor-referencia",
    description: "El chiste local que más pegó.",
    icon: "※",
    kind: "text",
    votingOpen: true,
    nominationCount: 3,
  },
  {
    id: "7",
    name: "Mejor ban del canal",
    slug: "mejor-ban",
    description: "El ban que el chat todavía celebra.",
    icon: "⛔",
    kind: "text",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "8",
    name: "Premio al VIP del año",
    slug: "vip-del-ano",
    description: "Quien más se sintió casa durante el año.",
    icon: "◆",
    kind: "text",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "9",
    name: "Mejor evento",
    slug: "mejor-evento",
    description: "La noche, el torneo o el especial que más se recuerda.",
    icon: "★",
    kind: "text",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "10",
    name: "Más ricachón",
    slug: "mas-ricachon",
    description: "El que soltó más bits.",
    icon: "✦",
    kind: "text",
    votingOpen: true,
    nominationCount: 3,
  },
  {
    id: "11",
    name: "Mejor buen samaritano",
    slug: "buen-samaritano",
    description: "El que regaló más suscripciones.",
    icon: "♥",
    kind: "text",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "12",
    name: "Mejor asesino del azar",
    slug: "asesino-del-azar",
    description: "Más batallas ganadas en deathroll. Se vota el nombre; no hace falta un registro automático.",
    icon: "☠",
    kind: "text",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "13",
    name: "Seguidor más castroso",
    slug: "mas-castroso",
    description: "El castro oficial del canal.",
    icon: "※",
    kind: "text",
    votingOpen: true,
    nominationCount: 2,
  },
  {
    id: "14",
    name: "First del chat",
    slug: "first-del-chat",
    description: "El que más veces llegó primero al chat.",
    icon: "①",
    kind: "text",
    votingOpen: true,
    nominationCount: 3,
  },
];

export const nominations: Nomination[] = [
  {
    id: "n1",
    categorySlug: "mejor-clip",
    kind: "clip",
    title: "El regreso del Paburo",
    description: "El clip que cerró el año con estilo.",
    clipUrl: "https://clips.twitch.tv/ExampleClipOne",
    clipType: "twitch",
    votes: 128,
    approved: true,
  },
  {
    id: "n2",
    categorySlug: "mejor-clip",
    kind: "clip",
    title: "Chat en llamas",
    description: "Cuando el chat explotó por 3 minutos seguidos.",
    clipUrl: "https://clips.twitch.tv/ExampleClipTwo",
    clipType: "twitch",
    votes: 97,
    approved: true,
  },
  {
    id: "n3",
    categorySlug: "mejor-clip",
    kind: "clip",
    title: "El plot twist",
    description: "Nadie vio venir ese giro.",
    clipUrl: "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    clipType: "youtube",
    votes: 84,
    approved: true,
  },
  {
    id: "n4",
    categorySlug: "mejor-clip",
    kind: "clip",
    title: "Corazones al máximo",
    description: "La comunidad en modo familia.",
    clipUrl: "https://clips.twitch.tv/ExampleClipFour",
    clipType: "twitch",
    votes: 71,
    approved: true,
  },
  {
    id: "n5",
    categorySlug: "pabs-fuera-de-contexto",
    kind: "clip",
    title: "¿Por qué hay un gato?",
    description: "Explicación pendiente desde hace 6 meses.",
    clipUrl: "https://clips.twitch.tv/RandomOne",
    clipType: "twitch",
    votes: 56,
    approved: true,
  },
  {
    id: "n6",
    categorySlug: "pabs-fuera-de-contexto",
    kind: "clip",
    title: "Teoría del chat",
    description: "5 minutos de filosofía accidental.",
    clipUrl: "https://clips.twitch.tv/RandomTwo",
    clipType: "twitch",
    votes: 49,
    approved: true,
  },
  {
    id: "n7",
    categorySlug: "pabs-fuera-de-contexto",
    kind: "clip",
    title: "El silencio incómodo",
    description: "Silencio. Luego risas. Luego caos.",
    clipUrl: "https://clips.twitch.tv/RandomThree",
    clipType: "twitch",
    votes: 41,
    approved: true,
  },
  {
    id: "n8",
    categorySlug: "mejor-manqueada",
    kind: "clip",
    title: "El salto eterno",
    description: "Una muerte evitable... y aún así.",
    clipUrl: "https://clips.twitch.tv/FailOne",
    clipType: "twitch",
    votes: 0,
    approved: true,
  },
  {
    id: "n9",
    categorySlug: "mejor-manqueada",
    kind: "clip",
    title: "Inventario vacío",
    description: "Confirmado: el loot no era real.",
    clipUrl: "https://clips.twitch.tv/FailTwo",
    clipType: "twitch",
    votes: 0,
    approved: true,
  },
  {
    id: "n10",
    categorySlug: "mejor-manqueada",
    kind: "clip",
    title: "Click equivocado",
    description: "Un botón. Un destino.",
    clipUrl: "https://clips.twitch.tv/FailThree",
    clipType: "twitch",
    votes: 0,
    approved: true,
  },
  {
    id: "n11",
    categorySlug: "clip-mas-gracioso",
    kind: "clip",
    title: "Clutch de la temporada",
    description: "1 HP y nervios de acero.",
    clipUrl: "https://clips.twitch.tv/EpicOne",
    clipType: "twitch",
    votes: 112,
    approved: true,
  },
  {
    id: "n12",
    categorySlug: "clip-mas-gracioso",
    kind: "clip",
    title: "La comeback",
    description: "Desde el abismo hasta el podio.",
    clipUrl: "https://clips.twitch.tv/EpicTwo",
    clipType: "twitch",
    votes: 88,
    approved: true,
  },
  {
    id: "n13",
    categorySlug: "mejor-interaccion",
    kind: "clip",
    title: "Chat eligió el destino",
    description: "Democracia caótica en vivo.",
    clipUrl: "https://clips.twitch.tv/ChatOne",
    clipType: "twitch",
    votes: 0,
    approved: true,
  },
  {
    id: "n14",
    categorySlug: "mejor-interaccion",
    kind: "clip",
    title: "Lectura de donaciones",
    description: "Emociones reales, chat en modo familia.",
    clipUrl: "https://clips.twitch.tv/ChatTwo",
    clipType: "twitch",
    votes: 0,
    approved: true,
  },
  {
    id: "n15",
    categorySlug: "mas-ricachon",
    kind: "text",
    title: "La racha infinita",
    description: "Nadie creyó que aguantaría tanto.",
    subject: "ViewerEjemplo",
    votes: 63,
    approved: true,
  },
  {
    id: "n16",
    categorySlug: "mas-ricachon",
    kind: "text",
    title: "Casi la rompe 12 veces",
    description: "Drama puro en cada intento.",
    subject: "OtroViewer",
    votes: 52,
    approved: true,
  },
  {
    id: "n17",
    categorySlug: "mas-ricachon",
    kind: "text",
    title: "Racha silenciosa",
    description: "Entró, ragió, salió legendario.",
    subject: "SilencioGPT",
    votes: 41,
    approved: true,
  },
  {
    id: "n18",
    categorySlug: "first-del-chat",
    kind: "text",
    title: "El eterno first",
    description: "Si el stream empieza, ya estaba escrito.",
    subject: "FirstKing",
    votes: 90,
    approved: true,
  },
  {
    id: "n19",
    categorySlug: "first-del-chat",
    kind: "text",
    title: "Almost first",
    description: "Siempre segundo. Casi leyenda.",
    subject: "SilverChat",
    votes: 44,
    approved: true,
  },
  {
    id: "n20",
    categorySlug: "first-del-chat",
    kind: "text",
    title: "Bot humano",
    description: "Sospechosamente consistente.",
    subject: "NotABot",
    votes: 38,
    approved: true,
  },
  {
    id: "n21",
    categorySlug: "mejor-referencia",
    kind: "text",
    title: "La del gato",
    description: "Si estuviste, ya sabes. Si no, pregunta.",
    subject: "Lore interno",
    votes: 77,
    approved: true,
  },
  {
    id: "n22",
    categorySlug: "mejor-referencia",
    kind: "text",
    title: "Pabstraps lore drop",
    description: "Referencia de 2024 que aún duele de risa.",
    subject: "Lore interno",
    votes: 61,
    approved: true,
  },
  {
    id: "n23",
    categorySlug: "mejor-referencia",
    kind: "text",
    title: "Esa frase",
    description: "Se volvió saludo oficial del chat.",
    subject: "Catchphrase",
    votes: 55,
    approved: true,
  },
  {
    id: "n24",
    categorySlug: "mejor-ban",
    kind: "text",
    title: "El ban anunciado",
    description: "El chat lo pidió en coro durante semanas.",
    subject: "UsuarioX",
    votes: 0,
    approved: true,
  },
  {
    id: "n25",
    categorySlug: "mejor-ban",
    kind: "text",
    title: "Timeout preventivo",
    description: "Todos sabían que iba a pasar.",
    subject: "UsuarioY",
    votes: 0,
    approved: true,
  },
  {
    id: "n26",
    categorySlug: "vip-del-ano",
    kind: "text",
    title: "El de siempre",
    description: "Estuvo en casi todas las noches.",
    subject: "Viewer VIP",
    votes: 40,
    approved: true,
  },
  {
    id: "n27",
    categorySlug: "vip-del-ano",
    kind: "text",
    title: "Llegó y se quedó",
    description: "De lurker a parte de la casa.",
    subject: "Otro VIP",
    votes: 28,
    approved: true,
  },
  {
    id: "n28",
    categorySlug: "mejor-evento",
    kind: "text",
    title: "La noche especial",
    description: "El especial que el chat sigue citando.",
    subject: "Evento del canal",
    votes: 33,
    approved: true,
  },
  {
    id: "n29",
    categorySlug: "mejor-evento",
    kind: "text",
    title: "El torneo",
    description: "Se armó competencia y nadie se fue temprano.",
    subject: "Torneo del canal",
    votes: 21,
    approved: true,
  },
  {
    id: "n30",
    categorySlug: "buen-samaritano",
    kind: "text",
    title: "Regalos para todo el chat",
    description: "Las suscripciones no pararon.",
    subject: "Samaritano",
    votes: 36,
    approved: true,
  },
  {
    id: "n31",
    categorySlug: "buen-samaritano",
    kind: "text",
    title: "El detalle silencioso",
    description: "Regaló sin pedir foco.",
    subject: "Otro samaritano",
    votes: 19,
    approved: true,
  },
  {
    id: "n32",
    categorySlug: "asesino-del-azar",
    kind: "text",
    title: "Imposible de leer",
    description: "Ganó los deathroll que nadie daba por hechos.",
    subject: "Tirador",
    votes: 24,
    approved: true,
  },
  {
    id: "n33",
    categorySlug: "asesino-del-azar",
    kind: "text",
    title: "La racha del dado",
    description: "El chat ya pedía que no tirara más.",
    subject: "Otro tirador",
    votes: 17,
    approved: true,
  },
  {
    id: "n34",
    categorySlug: "mas-castroso",
    kind: "text",
    title: "Castro oficial",
    description: "El seguimiento más insistente del año.",
    subject: "Castro",
    votes: 45,
    approved: true,
  },
  {
    id: "n35",
    categorySlug: "mas-castroso",
    kind: "text",
    title: "Segundo lugar, mismo delito",
    description: "Casi le gana el título.",
    subject: "Otro castro",
    votes: 22,
    approved: true,
  },
];

/** Mock de clips importados vía Twitch Helix (paginación real después) */
export const vaultClips: VaultClip[] = [
  {
    id: "c1",
    title: "Pelu mode",
    clipUrl: "https://clips.twitch.tv/ExampleVaultOne",
    createdAt: "2025-10-12",
    viewCount: 842,
    creatorName: "modAmigo",
    suggestedCategorySlug: "mejor-clip",
    status: "shortlist",
    notes: "Fuerte candidato",
  },
  {
    id: "c2",
    title: "Do a backflip!",
    clipUrl: "https://clips.twitch.tv/ExampleVaultTwo",
    createdAt: "2025-11-03",
    viewCount: 1204,
    creatorName: "viewer42",
    suggestedCategorySlug: "pabs-fuera-de-contexto",
    status: "inbox",
  },
  {
    id: "c3",
    title: "Atrape a un impostor",
    clipUrl: "https://clips.twitch.tv/ExampleVaultThree",
    createdAt: "2025-08-22",
    viewCount: 530,
    creatorName: "paburox",
    suggestedCategorySlug: "clip-mas-gracioso",
    status: "inbox",
  },
  {
    id: "c4",
    title: "Fail clásico",
    clipUrl: "https://clips.twitch.tv/ExampleVaultFour",
    createdAt: "2025-07-01",
    viewCount: 210,
    creatorName: "clipero",
    suggestedCategorySlug: "mejor-manqueada",
    status: "rejected",
    notes: "Muy similar a otro",
  },
];

export function getCategoryBySlug(slug: string) {
  return categories.find((category) => category.slug === slug);
}

export function getNominationsByCategory(slug: string) {
  return nominations
    .filter((nomination) => nomination.categorySlug === slug && nomination.approved)
    .sort((a, b) => b.votes - a.votes);
}

export function getResultsByCategory() {
  return categories.map((category) => {
    const ranked = getNominationsByCategory(category.slug);
    return {
      category,
      podium: ranked.slice(0, 3),
    };
  });
}
