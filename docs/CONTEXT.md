# Pabu Awards — Contexto

## Visión

Premiación tipo Óscares / Game Awards para la comunidad de **PaburoX**.
Comunidad pequeña: el equipo cura el contenido; el público **vota**.

Hay dos tipos de categoría/nominación:

- **Clip** — embeds de Twitch/YouTube (no se hostean videos)
- **Texto** — lore del canal: rachas, firsts, referencias, baneos, etc. (se lee, no se ve)

## Tres mundos

1. **Público — Votación** → `/`, `/votar`, `/votar/[slug]`
2. **Admin — Backstage** → `/admin`, vault, categorías, nominaciones
3. **Gala** → `/gala` (recorrido + revelación en stream)

## Pipeline de clips del canal (Vault)

Objetivo: recorrer **todos** los clips del canal, etiquetarlos y que mods + streamer elijan nominaciones.

```
Twitch Helix /clips (paginado)
        ↓
Vault (inbox)
        ↓  etiquetar categoría sugerida
Shortlist / Reject
        ↓  voto interno mods+streamer (opcional)
Nominación oficial → aparece en /votar
```

### API Twitch

- `GET https://api.twitch.tv/helix/clips?broadcaster_id={id}`
- Paginación con `cursor` hasta vaciar
- Campos útiles: id, url, title, created_at, view_count, thumbnail_url, creator_name
- Auth: App Access Token + Client-ID (en AWS Secrets Manager / SSM)
- Límites: respetar rate limit; sync en Lambda programada o botón “Sincronizar”

UI mock: `/admin/clips`

## Nominaciones de texto

Ejemplos:

- Mayor racha (persona)
- First del chat
- Mejor referencia (chiste local)
- Baneo más esperado

UI: card de lectura (sujeto + descripción), sin embed.
El público vota igual: 1 voto por categoría.

## Stack

| Capa | Tecnología |
|------|------------|
| Frontend | Astro + Tailwind |
| Hosting FE | Amplify / S3 + CloudFront |
| Backend | API Gateway + Lambda |
| DB | DynamoDB o Aurora |
| Auth | Cognito |
| Clips | Twitch Helix + embeds |
| Secrets | SSM / Secrets Manager |

## Fase actual

Mock UI completo del flujo. Datos en `src/data/mock.ts`.
Twitch sync y AWS pendientes.
