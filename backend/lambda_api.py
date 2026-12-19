"""
Pabu Awards — primera Lambda.
GET /health
GET /categories
POST /seed   (carga las categorías de ejemplo una sola vez)
"""

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

TABLE_NAME = os.environ.get("TABLE_NAME", "pabu-awards")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

CORS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Content-Type": "application/json",
}

CATEGORIES = [
    {"slug": "mejor-clip", "name": "Mejor clip", "description": "El clip que se queda con el año.", "icon": "★", "kind": "clip", "votingOpen": True},
    {"slug": "clip-mas-gracioso", "name": "Clip más gracioso", "description": "El que más hizo reír al chat.", "icon": "✦", "kind": "clip", "votingOpen": True},
    {"slug": "mejor-manqueada", "name": "Mejor manqueada del Paburito", "description": "El fail del stream que todavía duele.", "icon": "☠", "kind": "clip", "votingOpen": True},
    {"slug": "pabs-fuera-de-contexto", "name": "Mejor Pabs fuera de contexto", "description": "Un clip de Pabu que, sin contexto, es otra cosa.", "icon": "⚡", "kind": "clip", "votingOpen": True},
    {"slug": "mejor-interaccion", "name": "Mejor interacción con el chat", "description": "Cuando el chat y el stream se pusieron de acuerdo.", "icon": "♥", "kind": "clip", "votingOpen": True},
    {"slug": "mejor-referencia", "name": "Mejor Referencia", "description": "El chiste local que más pegó.", "icon": "※", "kind": "text", "votingOpen": True},
    {"slug": "mejor-ban", "name": "Mejor ban del canal", "description": "El ban que el chat todavía celebra.", "icon": "⛔", "kind": "text", "votingOpen": True},
    {"slug": "vip-del-ano", "name": "Premio al VIP del año", "description": "Quien más se sintió casa durante el año.", "icon": "◆", "kind": "text", "votingOpen": True},
    {"slug": "mejor-evento", "name": "Mejor evento", "description": "La noche, el torneo o el especial que más se recuerda.", "icon": "★", "kind": "text", "votingOpen": True},
    {"slug": "mas-ricachon", "name": "Más ricachón", "description": "El que soltó más bits.", "icon": "✦", "kind": "text", "votingOpen": True},
    {"slug": "buen-samaritano", "name": "Mejor buen samaritano", "description": "El que regaló más suscripciones.", "icon": "♥", "kind": "text", "votingOpen": True},
    {"slug": "asesino-del-azar", "name": "Mejor asesino del azar", "description": "Más batallas ganadas en deathroll. Se vota el nombre; no hace falta un registro automático.", "icon": "☠", "kind": "text", "votingOpen": True},
    {"slug": "mas-castroso", "name": "Seguidor más castroso", "description": "El castro oficial del canal.", "icon": "※", "kind": "text", "votingOpen": True},
    {"slug": "first-del-chat", "name": "First del chat", "description": "El que más veces llegó primero al chat.", "icon": "①", "kind": "text", "votingOpen": True},
]


def response(status, body):
    return {"statusCode": status, "headers": CORS, "body": json.dumps(body, ensure_ascii=False)}


def route_of(event):
    method = event.get("httpMethod")
    path = event.get("path") or event.get("rawPath") or "/"
    http = (event.get("requestContext") or {}).get("http") or {}
    method = method or http.get("method") or "GET"
    return method.upper(), path.rstrip("/") or "/"


def list_categories_raw():
    found = []
    scan = table.scan(
        FilterExpression="sk = :meta AND begins_with(pk, :cat)",
        ExpressionAttributeValues={":meta": "META", ":cat": "CAT#"},
    )
    found.extend(scan.get("Items", []))
    while scan.get("LastEvaluatedKey"):
        scan = table.scan(
            FilterExpression="sk = :meta AND begins_with(pk, :cat)",
            ExpressionAttributeValues={":meta": "META", ":cat": "CAT#"},
            ExclusiveStartKey=scan["LastEvaluatedKey"],
        )
        found.extend(scan.get("Items", []))
    return found


def list_categories():
    found = list_categories_raw()
    found.sort(key=lambda item: item.get("name", ""))
    return [
        {
            "slug": item.get("slug"),
            "name": item.get("name"),
            "description": item.get("description"),
            "icon": item.get("icon"),
            "kind": item.get("kind"),
            "votingOpen": bool(item.get("votingOpen")),
        }
        for item in found
    ]


def seed_categories():
    keep = {category["slug"] for category in CATEGORIES}
    removed = 0
    for item in list_categories_raw():
        if item.get("slug") not in keep:
            table.delete_item(Key={"pk": item["pk"], "sk": item["sk"]})
            removed += 1
    for category in CATEGORIES:
        table.put_item(
            Item={
                "pk": f"CAT#{category['slug']}",
                "sk": "META",
                **category,
            }
        )
    return {"written": len(CATEGORIES), "removed": removed}


def suggest_clip(title, game, views):
    text = f"{title.split('|')[0]} {game}".lower()
    if re.search(r"\b(fail|muerte|mor[ií]|cuello|rip|eldenrin)\b|me ca[ií]|hospital", text):
        return "mejor-manqueada"
    if re.search(r"tomodachi|drink|wasted|barba|cuca|\brisa\b|jaja|\bmii\b|drama|vestidito", text):
        return "clip-mas-gracioso"
    if re.search(r"\b(sponsor|brandon|bits|chat)\b|\bsub\b|dona", text):
        return "mejor-interaccion"
    if game == "Just Chatting":
        return "pabs-fuera-de-contexto"
    if views >= 40:
        return "mejor-clip"
    return "revisar"


def twitch_json(url, client_id, token, data=None):
    request = urllib.request.Request(
        url,
        data=data,
        method="POST" if data else "GET",
        headers={"Client-Id": client_id, "Authorization": f"Bearer {token}"} if token else {},
    )
    with urllib.request.urlopen(request, timeout=20) as result:
        return json.loads(result.read().decode())


def sync_clips():
    client_id = os.environ.get("TWITCH_CLIENT_ID", "")
    client_secret = os.environ.get("TWITCH_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        raise RuntimeError("Faltan TWITCH_CLIENT_ID y TWITCH_CLIENT_SECRET en la función")

    form = urllib.parse.urlencode(
        {"client_id": client_id, "client_secret": client_secret, "grant_type": "client_credentials"}
    ).encode()
    token = twitch_json("https://id.twitch.tv/oauth2/token", client_id, "", form)["access_token"]
    user = twitch_json("https://api.twitch.tv/helix/users?login=paburox", client_id, token)["data"][0]

    state = table.get_item(Key={"pk": "VAULT", "sk": "SYNC"}).get("Item") or {}
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime.now(timezone.utc)
    if state.get("done") or not state.get("cursor"):
        cursor = start
    else:
        cursor = datetime.strptime(state["cursor"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

    found = {}
    if cursor < end:
        window_end = min(cursor + timedelta(days=7), end)
        page = ""
        while True:
            query = urllib.parse.urlencode(
                {
                    "broadcaster_id": user["id"],
                    "first": 100,
                    "started_at": cursor.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "ended_at": window_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    **({"after": page} if page else {}),
                }
            )
            body = twitch_json(f"https://api.twitch.tv/helix/clips?{query}", client_id, token)
            for clip in body.get("data", []):
                found[clip["id"]] = clip
            page = (body.get("pagination") or {}).get("cursor") or ""
            if not page:
                break
        cursor = window_end

    game_ids = list({clip.get("game_id") for clip in found.values() if clip.get("game_id")})
    games = {}
    if game_ids:
        query = "&".join(f"id={game_id}" for game_id in game_ids[:100])
        for game in twitch_json(f"https://api.twitch.tv/helix/games?{query}", client_id, token).get("data", []):
            games[game["id"]] = game["name"]

    if found:
        with table.batch_writer() as batch:
            for clip in found.values():
                game = games.get(clip.get("game_id"), "Desconocido")
                batch.put_item(
                    Item={
                        "pk": "VAULT",
                        "sk": f"CLIP#{clip['id']}",
                        "id": clip["id"],
                        "url": clip["url"],
                        "title": clip.get("title") or "",
                        "creator": clip.get("creator_name") or "",
                        "date": (clip.get("created_at") or "")[:10],
                        "views": int(clip.get("view_count") or 0),
                        "game": game,
                        "thumb": clip.get("thumbnail_url") or "",
                        "suggestion": suggest_clip(clip.get("title") or "", game, int(clip.get("view_count") or 0)),
                    }
                )

    done = cursor >= end
    table.put_item(
        Item={
            "pk": "VAULT",
            "sk": "SYNC",
            "cursor": cursor.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "done": done,
        }
    )
    return {"imported": len(found), "done": done, "through": cursor.strftime("%Y-%m-%d")}


def list_clips():
    found = []
    query = {"KeyConditionExpression": Key("pk").eq("VAULT") & Key("sk").begins_with("CLIP#")}
    page = table.query(**query)
    found.extend(page.get("Items", []))
    while page.get("LastEvaluatedKey"):
        page = table.query(**query, ExclusiveStartKey=page["LastEvaluatedKey"])
        found.extend(page.get("Items", []))
    found.sort(key=lambda item: int(item.get("views") or 0), reverse=True)
    return [
        {
            "id": item.get("id"),
            "url": item.get("url"),
            "title": (item.get("title") or "").split("|")[0].strip(),
            "creator": item.get("creator"),
            "date": item.get("date"),
            "views": int(item.get("views") or 0),
            "game": item.get("game"),
            "thumb": item.get("thumb"),
            "suggestion": item.get("suggestion") or "revisar",
        }
        for item in found
    ]


def lambda_handler(event, context):
    method, path = route_of(event or {})
    if method == "OPTIONS":
        return response(200, {})

    try:
        if path.endswith("/health"):
            return response(200, {"ok": True, "table": TABLE_NAME})
        if path.endswith("/categories") and method == "GET":
            return response(200, {"categories": list_categories()})
        if path.endswith("/seed") and method == "POST":
            return response(200, {"seeded": seed_categories()})
        if path.endswith("/clips/sync") and method == "POST":
            return response(200, sync_clips())
        if path.endswith("/clips") and method == "GET":
            return response(200, {"clips": list_clips()})
        return response(404, {"error": "Ruta no encontrada", "path": path})
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:300]
        print(detail)
        return response(500, {"error": f"Twitch respondió {error.code}", "detail": detail})
    except RuntimeError as error:
        return response(500, {"error": str(error)})
    except ClientError as error:
        print(error)
        return response(500, {"error": "No se pudo hablar con la tabla"})
    except Exception as error:
        print(error)
        return response(500, {"error": str(error)})
