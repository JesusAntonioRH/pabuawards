import { readFileSync, writeFileSync, mkdirSync } from "node:fs";

const env = Object.fromEntries(
  readFileSync(new URL("../.env", import.meta.url), "utf8")
    .split(/\r?\n/)
    .filter((line) => line.includes("="))
    .map((line) => {
      const index = line.indexOf("=");
      return [line.slice(0, index), line.slice(index + 1)];
    }),
);

const clientId = env.TWITCH_CLIENT_ID;
const clientSecret = env.TWITCH_CLIENT_SECRET;
const login = "paburox";

const tokenResponse = await fetch("https://id.twitch.tv/oauth2/token", {
  method: "POST",
  headers: { "Content-Type": "application/x-www-form-urlencoded" },
  body: new URLSearchParams({
    client_id: clientId,
    client_secret: clientSecret,
    grant_type: "client_credentials",
  }),
});
if (!tokenResponse.ok) throw new Error(`token ${tokenResponse.status}`);
const { access_token: token } = await tokenResponse.json();
const headers = { "Client-Id": clientId, Authorization: `Bearer ${token}` };

const userResponse = await fetch(`https://api.twitch.tv/helix/users?login=${login}`, { headers });
const user = (await userResponse.json()).data[0];
if (!user) throw new Error("canal no encontrado");

const clips = new Map();
const start = new Date("2026-01-01T00:00:00Z");
const end = new Date("2026-12-11T00:00:00Z");

for (let cursor = new Date(start); cursor < end; ) {
  const windowStart = new Date(cursor);
  const windowEnd = new Date(cursor);
  windowEnd.setUTCDate(windowEnd.getUTCDate() + 7);
  if (windowEnd > end) windowEnd.setTime(end.getTime());

  let page = "";
  do {
    const url = new URL("https://api.twitch.tv/helix/clips");
    url.searchParams.set("broadcaster_id", user.id);
    url.searchParams.set("first", "100");
    url.searchParams.set("started_at", windowStart.toISOString());
    url.searchParams.set("ended_at", windowEnd.toISOString());
    if (page) url.searchParams.set("after", page);
    const response = await fetch(url, { headers });
    if (!response.ok) throw new Error(`clips ${response.status} ${await response.text()}`);
    const body = await response.json();
    for (const clip of body.data ?? []) clips.set(clip.id, clip);
    page = body.pagination?.cursor ?? "";
  } while (page);

  cursor = windowEnd;
}

const gameIds = [...new Set([...clips.values()].map((clip) => clip.game_id).filter(Boolean))];
const games = new Map();
for (let index = 0; index < gameIds.length; index += 100) {
  const url = new URL("https://api.twitch.tv/helix/games");
  for (const id of gameIds.slice(index, index + 100)) url.searchParams.append("id", id);
  const response = await fetch(url, { headers });
  if (!response.ok) throw new Error(`games ${response.status}`);
  for (const game of (await response.json()).data ?? []) games.set(game.id, game.name);
}

const rows = [...clips.values()]
  .map((clip) => ({
    id: clip.id,
    url: clip.url,
    title: clip.title,
    creatorName: clip.creator_name,
    createdAt: clip.created_at,
    viewCount: clip.view_count,
    duration: clip.duration,
    game: games.get(clip.game_id) ?? "Desconocido",
    thumbnailUrl: clip.thumbnail_url,
  }))
  .sort((a, b) => b.viewCount - a.viewCount);

mkdirSync(new URL("../data", import.meta.url), { recursive: true });
writeFileSync(new URL("../data/clips-2026.json", import.meta.url), JSON.stringify(rows));

const byGame = new Map();
for (const row of rows) byGame.set(row.game, (byGame.get(row.game) ?? 0) + 1);
const summary = [...byGame.entries()].sort((a, b) => b[1] - a[1]);
console.log(`clips=${rows.length} games=${summary.length}`);
for (const [game, count] of summary.slice(0, 25)) console.log(`${count}\t${game}`);
