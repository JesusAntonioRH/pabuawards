# Pabu Awards

Premiación de la comunidad **PaburoX / Pabstraps**.

## Flujo

| Área | Rutas | Quién |
|------|-------|-------|
| Home | `/` | Todos — marca + botón **Votar** |
| Votación | `/votar`, `/votar/[slug]` | Comunidad |
| Admin | `/admin`, `/admin/categorias`, `/admin/nominaciones` | Equipo |
| Gala | `/gala` | Streamer / admin en vivo |

## Stack

- Frontend: Astro + Tailwind (UI mock)
- Backend futuro: AWS (API Gateway, Lambda, Cognito, DynamoDB/Aurora)

## Scripts

```bash
npm.cmd run dev
npm.cmd run build
```

En PowerShell, si `npm` falla por Execution Policy, usa `npm.cmd`.
