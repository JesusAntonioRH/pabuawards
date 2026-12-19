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
  surprise: boolean;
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
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "2",
    name: "Clip más gracioso",
    slug: "clip-mas-gracioso",
    description: "El que más hizo reír al chat.",
    icon: "✦",
    kind: "clip",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "3",
    name: "Mejor manqueada del Paburito",
    slug: "mejor-manqueada",
    description: "El fail del stream que todavía duele.",
    icon: "☠",
    kind: "clip",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "4",
    name: "Mejor Pabs fuera de contexto",
    slug: "pabs-fuera-de-contexto",
    description: "Un clip de Pabu que, sin contexto, es otra cosa.",
    icon: "⚡",
    kind: "clip",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "5",
    name: "Mejor interacción con el chat",
    slug: "mejor-interaccion",
    description: "Cuando el chat y el stream se pusieron de acuerdo.",
    icon: "♥",
    kind: "clip",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "6",
    name: "Mejor Referencia",
    slug: "mejor-referencia",
    description: "El chiste local que más pegó.",
    icon: "※",
    kind: "text",
    votingOpen: false,
    surprise: true,
    nominationCount: 0,
  },
  {
    id: "7",
    name: "Mejor ban del canal",
    slug: "mejor-ban",
    description: "El ban que el chat todavía celebra.",
    icon: "⛔",
    kind: "text",
    votingOpen: false,
    surprise: true,
    nominationCount: 0,
  },
  {
    id: "8",
    name: "Racha más larga del canal",
    slug: "racha-mas-larga",
    description: "La racha más larga del stream. La elige el equipo.",
    icon: "◆",
    kind: "text",
    votingOpen: false,
    surprise: true,
    nominationCount: 0,
  },
  {
    id: "9",
    name: "Mejor evento",
    slug: "mejor-evento",
    description: "La noche, el torneo o el especial que más se recuerda.",
    icon: "★",
    kind: "clip",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "10",
    name: "Más ricachón",
    slug: "mas-ricachon",
    description: "El que soltó más bits.",
    icon: "✦",
    kind: "text",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "11",
    name: "Mejor buen samaritano",
    slug: "buen-samaritano",
    description: "El que regaló más suscripciones.",
    icon: "♥",
    kind: "text",
    votingOpen: true,
    surprise: false,
    nominationCount: 0,
  },
  {
    id: "12",
    name: "Mejor asesino del azar",
    slug: "asesino-del-azar",
    description: "El mejor en los deathroll del chat. Lo elige el equipo.",
    icon: "☠",
    kind: "text",
    votingOpen: false,
    surprise: true,
    nominationCount: 0,
  },
  {
    id: "13",
    name: "Seguidor más castroso",
    slug: "mas-castroso",
    description: "El castro oficial del canal.",
    icon: "※",
    kind: "text",
    votingOpen: false,
    surprise: true,
    nominationCount: 0,
  },
  {
    id: "14",
    name: "First del chat",
    slug: "first-del-chat",
    description: "El que más veces llegó primero al chat.",
    icon: "①",
    kind: "text",
    votingOpen: false,
    surprise: true,
    nominationCount: 0,
  },
];
