"""
Pabu Awards — Lambda.
GET /health
GET /categories
POST /seed
POST /votes
GET /votes?device=
GET /results
GET /awards
POST /awards
GET /nominations?category=
POST /nominations
POST /clips/sync
GET /clips
"""

import hashlib
import hmac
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
dynamo_client = boto3.client("dynamodb")
table = dynamodb.Table(TABLE_NAME)

CORS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Content-Type": "application/json",
}

CATEGORIES = [
    {"slug": "mejor-clip", "name": "Mejor clip", "description": "El clip que se queda con el año.", "icon": "★", "kind": "clip", "votingOpen": True, "surprise": False},
    {"slug": "clip-mas-gracioso", "name": "Clip más gracioso", "description": "El que más hizo reír al chat.", "icon": "✦", "kind": "clip", "votingOpen": True, "surprise": False},
    {"slug": "mejor-manqueada", "name": "Mejor manqueada del Paburito", "description": "El fail del stream que todavía duele.", "icon": "☠", "kind": "clip", "votingOpen": True, "surprise": False},
    {"slug": "pabs-fuera-de-contexto", "name": "Mejor Pabs fuera de contexto", "description": "Un clip de Pabu que, sin contexto, es otra cosa.", "icon": "⚡", "kind": "clip", "votingOpen": True, "surprise": False},
    {"slug": "mejor-interaccion", "name": "Mejor interacción con el chat", "description": "Cuando el chat y el stream se pusieron de acuerdo.", "icon": "♥", "kind": "clip", "votingOpen": True, "surprise": False},
    {"slug": "mejor-referencia", "name": "Mejor Referencia", "description": "El chiste local que más pegó.", "icon": "※", "kind": "text", "votingOpen": False, "surprise": True},
    {"slug": "mejor-ban", "name": "Mejor ban del canal", "description": "El ban que el chat todavía celebra.", "icon": "⛔", "kind": "text", "votingOpen": False, "surprise": True},
    {"slug": "racha-mas-larga", "name": "Racha más larga del canal", "description": "La racha más larga del stream. La elige el equipo.", "icon": "◆", "kind": "text", "votingOpen": False, "surprise": True},
    {"slug": "mejor-evento", "name": "Mejor evento", "description": "La noche, el torneo o el especial que más se recuerda.", "icon": "★", "kind": "clip", "votingOpen": True, "surprise": False},
    {"slug": "mas-ricachon", "name": "Más ricachón", "description": "El que soltó más bits.", "icon": "✦", "kind": "text", "votingOpen": True, "surprise": False},
    {"slug": "buen-samaritano", "name": "Mejor buen samaritano", "description": "El que regaló más suscripciones.", "icon": "♥", "kind": "text", "votingOpen": True, "surprise": False},
    {"slug": "asesino-del-azar", "name": "Mejor asesino del azar", "description": "El mejor en los deathroll del chat. Lo elige el equipo.", "icon": "☠", "kind": "text", "votingOpen": False, "surprise": True},
    {"slug": "mas-castroso", "name": "Seguidor más castroso", "description": "El castro oficial del canal.", "icon": "※", "kind": "text", "votingOpen": False, "surprise": True},
    {"slug": "first-del-chat", "name": "First del chat", "description": "El que más veces llegó primero al chat.", "icon": "①", "kind": "text", "votingOpen": False, "surprise": True},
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


def list_categories(include_surprise=False):
    found = list_categories_raw()
    found.sort(key=lambda item: item.get("name", ""))
    categories = []
    for item in found:
        surprise = bool(item.get("surprise"))
        if surprise and not include_surprise:
            continue
        categories.append(
            {
                "slug": item.get("slug"),
                "name": item.get("name"),
                "description": item.get("description"),
                "icon": item.get("icon"),
                "kind": item.get("kind"),
                "votingOpen": bool(item.get("votingOpen")) and not surprise,
                "surprise": surprise,
            }
        )
    return categories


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


DEVICE_RE = re.compile(r"^[A-Za-z0-9-]{8,80}$")


def read_json(event):
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        import base64

        raw = base64.b64decode(raw).decode("utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as error:
        raise ValueError("El voto no llegó en JSON") from error
    if not isinstance(data, dict):
        raise ValueError("El voto no llegó en JSON")
    return data


def clean_device(device):
    device = str(device or "")
    if not DEVICE_RE.match(device):
        raise ValueError("Dispositivo inválido")
    return device


def find_nomination(slug, nom_id):
    stored = table.get_item(Key={"pk": f"CAT#{slug}", "sk": f"NOM#{nom_id}"}).get("Item")
    if stored:
        return {"category": slug, "title": stored.get("title") or ""}
    return None


def clip_slug(url):
    text = str(url or "").strip()
    if "twitch.tv/" not in text:
        raise ValueError("El clip tiene que ser un link de Twitch")
    slug = text.rstrip("/").split("/")[-1].split("?")[0]
    if not slug or len(slug) > 120:
        raise ValueError("El link del clip no se entiende")
    return text, slug


def list_nominations(slug):
    slug = str(slug or "")
    if not slug:
        raise ValueError("Falta la categoría")
    found = []
    query = {"KeyConditionExpression": Key("pk").eq(f"CAT#{slug}") & Key("sk").begins_with("NOM#")}
    page = table.query(**query)
    found.extend(page.get("Items", []))
    while page.get("LastEvaluatedKey"):
        page = table.query(**query, ExclusiveStartKey=page["LastEvaluatedKey"])
        found.extend(page.get("Items", []))
    found.sort(key=lambda item: item.get("sk", ""))
    return [
        {
            "id": item.get("id"),
            "title": item.get("title"),
            "clipUrl": item.get("clipUrl") or "",
            "clipSlug": item.get("clipSlug") or "",
        }
        for item in found[:3]
    ]


def save_nominations(payload):
    slug = str(payload.get("category") or "")
    if slug != "mejor-evento":
        raise ValueError("Por ahora solo Mejor evento se carga a mano")
    stored = table.get_item(Key={"pk": f"CAT#{slug}", "sk": "META"}).get("Item")
    if not stored:
        raise ValueError("Esa categoría todavía no está en la tabla. Corre el seed.")

    incoming = payload.get("nominations") or []
    if not isinstance(incoming, list) or not incoming:
        raise ValueError("Escribe al menos una opción")
    if len(incoming) > 3:
        raise ValueError("Máximo 3 opciones")

    cleaned = []
    for index, item in enumerate(incoming, start=1):
        if not isinstance(item, dict):
            raise ValueError("Cada opción necesita nombre y clip")
        title = clean_name(item.get("title"), "el nombre del evento")
        clip_url, slug_clip = clip_slug(item.get("clipUrl"))
        cleaned.append({"id": f"e{index}", "title": title, "clipUrl": clip_url, "clipSlug": slug_clip})

    existing = list_nominations(slug)
    keep = {item["id"] for item in cleaned}
    for item in existing:
        if item["id"] not in keep:
            table.delete_item(Key={"pk": f"CAT#{slug}", "sk": f"NOM#{item['id']}"})
    for item in cleaned:
        table.put_item(
            Item={
                "pk": f"CAT#{slug}",
                "sk": f"NOM#{item['id']}",
                "id": item["id"],
                "category": slug,
                "title": item["title"],
                "clipUrl": item["clipUrl"],
                "clipSlug": item["clipSlug"],
            }
        )
    return {"saved": True, "nominations": cleaned}


def cast_vote(payload):
    device = clean_device(payload.get("deviceId"))
    slug = str(payload.get("category") or "")
    nom_id = str(payload.get("nominationId") or "")
    nomination = find_nomination(slug, nom_id)
    if not nomination:
        raise ValueError("Ese nominado no pertenece a la categoría")

    category = table.get_item(Key={"pk": f"CAT#{slug}", "sk": "META"}).get("Item")
    if not category:
        raise ValueError("Esa categoría no existe")
    if category.get("surprise") or not category.get("votingOpen"):
        raise ValueError("La votación de esta categoría está cerrada")

    vote_key = {"pk": f"DEVICE#{device}", "sk": f"CAT#{slug}"}
    previous = table.get_item(Key=vote_key).get("Item")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if previous and previous.get("nominationId") == nom_id:
        return {"saved": True, "changed": False, "category": slug, "nominationId": nom_id, "title": nomination["title"]}

    if not previous:
        dynamo_client.transact_write_items(
            TransactItems=[
                {
                    "Put": {
                        "TableName": TABLE_NAME,
                        "Item": {
                            "pk": {"S": vote_key["pk"]},
                            "sk": {"S": vote_key["sk"]},
                            "deviceId": {"S": device},
                            "category": {"S": slug},
                            "nominationId": {"S": nom_id},
                            "title": {"S": nomination["title"]},
                            "updatedAt": {"S": now},
                        },
                        "ConditionExpression": "attribute_not_exists(pk)",
                    }
                },
                {
                    "Update": {
                        "TableName": TABLE_NAME,
                        "Key": {"pk": {"S": f"CAT#{slug}"}, "sk": {"S": f"TALLY#{nom_id}"}},
                        "UpdateExpression": "ADD votes :one SET nominationId = :nom, category = :cat, title = :title",
                        "ExpressionAttributeValues": {
                            ":one": {"N": "1"},
                            ":nom": {"S": nom_id},
                            ":cat": {"S": slug},
                            ":title": {"S": nomination["title"]},
                        },
                    }
                },
                {
                    "Update": {
                        "TableName": TABLE_NAME,
                        "Key": {"pk": {"S": vote_key["pk"]}, "sk": {"S": "META"}},
                        "UpdateExpression": "SET deviceId = :device, createdAt = if_not_exists(createdAt, :now)",
                        "ExpressionAttributeValues": {":device": {"S": device}, ":now": {"S": now}},
                    }
                },
            ]
        )
        return {"saved": True, "changed": False, "category": slug, "nominationId": nom_id, "title": nomination["title"]}

    old_id = previous.get("nominationId")
    dynamo_client.transact_write_items(
        TransactItems=[
            {
                "Update": {
                    "TableName": TABLE_NAME,
                    "Key": {"pk": {"S": vote_key["pk"]}, "sk": {"S": vote_key["sk"]}},
                    "UpdateExpression": "SET nominationId = :nom, title = :title, updatedAt = :now",
                    "ConditionExpression": "nominationId = :old",
                    "ExpressionAttributeValues": {
                        ":nom": {"S": nom_id},
                        ":title": {"S": nomination["title"]},
                        ":now": {"S": now},
                        ":old": {"S": old_id},
                    },
                }
            },
            {
                "Update": {
                    "TableName": TABLE_NAME,
                    "Key": {"pk": {"S": f"CAT#{slug}"}, "sk": {"S": f"TALLY#{old_id}"}},
                    "UpdateExpression": "ADD votes :minus",
                    "ConditionExpression": "votes >= :one",
                    "ExpressionAttributeValues": {":minus": {"N": "-1"}, ":one": {"N": "1"}},
                }
            },
            {
                "Update": {
                    "TableName": TABLE_NAME,
                    "Key": {"pk": {"S": f"CAT#{slug}"}, "sk": {"S": f"TALLY#{nom_id}"}},
                    "UpdateExpression": "ADD votes :one SET nominationId = :nom, category = :cat, title = :title",
                    "ExpressionAttributeValues": {
                        ":one": {"N": "1"},
                        ":nom": {"S": nom_id},
                        ":cat": {"S": slug},
                        ":title": {"S": nomination["title"]},
                    },
                }
            },
        ]
    )
    return {"saved": True, "changed": True, "category": slug, "nominationId": nom_id, "title": nomination["title"]}


def list_device_votes(device):
    device = clean_device(device)
    found = []
    query = {"KeyConditionExpression": Key("pk").eq(f"DEVICE#{device}") & Key("sk").begins_with("CAT#")}
    page = table.query(**query)
    found.extend(page.get("Items", []))
    while page.get("LastEvaluatedKey"):
        page = table.query(**query, ExclusiveStartKey=page["LastEvaluatedKey"])
        found.extend(page.get("Items", []))
    return [
        {
            "category": item.get("category"),
            "nominationId": item.get("nominationId"),
            "title": item.get("title"),
            "updatedAt": item.get("updatedAt"),
        }
        for item in found
    ]


def list_results():
    results = []
    for category in CATEGORIES:
        slug = category["slug"]
        found = []
        query = {"KeyConditionExpression": Key("pk").eq(f"CAT#{slug}") & Key("sk").begins_with("TALLY#")}
        page = table.query(**query)
        found.extend(page.get("Items", []))
        while page.get("LastEvaluatedKey"):
            page = table.query(**query, ExclusiveStartKey=page["LastEvaluatedKey"])
            found.extend(page.get("Items", []))
        tallies = [
            {
                "nominationId": item.get("nominationId"),
                "title": item.get("title"),
                "votes": int(item.get("votes") or 0),
            }
            for item in found
        ]
        tallies.sort(key=lambda item: item["votes"], reverse=True)
        results.append({"category": slug, "name": category["name"], "nominations": tallies})
    return results


def clean_name(value, field):
    name = " ".join(str(value or "").split())
    if not name:
        raise ValueError(f"Falta {field}")
    if len(name) > 80:
        raise ValueError(f"{field} es demasiado largo")
    return name


def save_award(payload):
    slug = str(payload.get("category") or "")
    category = next((item for item in CATEGORIES if item["slug"] == slug), None)
    if not category:
        raise ValueError("Esa categoría no existe")
    if not category.get("surprise"):
        raise ValueError("Esa categoría se decide por votación")

    stored = table.get_item(Key={"pk": f"CAT#{slug}", "sk": "META"}).get("Item")
    if not stored:
        raise ValueError("Esa categoría todavía no está en la tabla. Corre el seed.")

    winner = clean_name(payload.get("winner"), "el ganador")
    mentions = []
    for item in payload.get("mentions") or []:
        name = " ".join(str(item or "").split())
        if not name:
            continue
        if len(name) > 80:
            raise ValueError("Una mención es demasiado larga")
        if name not in mentions and name != winner:
            mentions.append(name)
    if len(mentions) > 5:
        raise ValueError("Máximo 5 menciones")

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    table.put_item(
        Item={
            "pk": f"CAT#{slug}",
            "sk": "AWARD",
            "category": slug,
            "winner": winner,
            "mentions": mentions,
            "updatedAt": now,
        }
    )
    return {"saved": True, "category": slug, "winner": winner, "mentions": mentions, "updatedAt": now}


def list_awards():
    awards = []
    for category in CATEGORIES:
        if not category.get("surprise"):
            continue
        item = table.get_item(Key={"pk": f"CAT#{category['slug']}", "sk": "AWARD"}).get("Item")
        awards.append(
            {
                "category": category["slug"],
                "name": category["name"],
                "winner": (item or {}).get("winner") or "",
                "mentions": list((item or {}).get("mentions") or []),
                "updatedAt": (item or {}).get("updatedAt") or "",
            }
        )
    return awards


def admin_secret():
    secret = os.environ.get("ADMIN_SECRET") or os.environ.get("ADMIN_PASSWORD") or ""
    if not secret:
        raise RuntimeError("Falta ADMIN_PASSWORD en la función")
    return secret


def admin_token():
    return hmac.new(admin_secret().encode(), b"pabu-admin", hashlib.sha256).hexdigest()


def login_admin(payload):
    expected = os.environ.get("ADMIN_PASSWORD") or ""
    if not expected:
        raise RuntimeError("Falta ADMIN_PASSWORD en la función")
    given = str(payload.get("password") or "")
    left = hashlib.sha256(given.encode()).digest()
    right = hashlib.sha256(expected.encode()).digest()
    if not hmac.compare_digest(left, right):
        raise PermissionError("Clave incorrecta")
    return {"token": admin_token()}


def require_admin(event):
    if event.get("adminPassword"):
        login_admin({"password": event.get("adminPassword")})
        return
    headers = event.get("headers") or {}
    auth = headers.get("authorization") or headers.get("Authorization") or ""
    token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
    expected = admin_token()
    if not token or not hmac.compare_digest(token, expected):
        raise PermissionError("Necesitas entrar como admin")


def lambda_handler(event, context):
    method, path = route_of(event or {})
    if method == "OPTIONS":
        return response(200, {})

    try:
        if path.endswith("/health"):
            return response(200, {"ok": True, "table": TABLE_NAME})
        if path.endswith("/admin/login") and method == "POST":
            return response(200, login_admin(read_json(event)))
        if path.endswith("/categories") and method == "GET":
            params = event.get("queryStringParameters") or {}
            include_all = params.get("all") == "1"
            if include_all:
                require_admin(event)
            return response(200, {"categories": list_categories(include_all)})
        if path.endswith("/seed") and method == "POST":
            require_admin(event)
            return response(200, {"seeded": seed_categories()})
        if path.endswith("/clips/sync") and method == "POST":
            require_admin(event)
            return response(200, sync_clips())
        if path.endswith("/clips") and method == "GET":
            return response(200, {"clips": list_clips()})
        if path.endswith("/votes") and method == "POST":
            return response(200, cast_vote(read_json(event)))
        if path.endswith("/votes") and method == "GET":
            params = event.get("queryStringParameters") or {}
            return response(200, {"votes": list_device_votes(params.get("device"))})
        if path.endswith("/results") and method == "GET":
            require_admin(event)
            return response(200, {"results": list_results()})
        if path.endswith("/awards") and method == "GET":
            require_admin(event)
            return response(200, {"awards": list_awards()})
        if path.endswith("/awards") and method == "POST":
            require_admin(event)
            return response(200, save_award(read_json(event)))
        if path.endswith("/nominations") and method == "GET":
            params = event.get("queryStringParameters") or {}
            return response(200, {"nominations": list_nominations(params.get("category"))})
        if path.endswith("/nominations") and method == "POST":
            require_admin(event)
            return response(200, save_nominations(read_json(event)))
        return response(404, {"error": "Ruta no encontrada", "path": path})
    except PermissionError as error:
        return response(401, {"error": str(error)})
    except ValueError as error:
        return response(400, {"error": str(error)})
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:300]
        print(detail)
        return response(500, {"error": f"Twitch respondió {error.code}", "detail": detail})
    except RuntimeError as error:
        return response(500, {"error": str(error)})
    except ClientError as error:
        print(error)
        code = error.response.get("Error", {}).get("Code", "")
        if code == "TransactionCanceledException":
            return response(409, {"error": "El voto chocó con otro intento. Vuelve a guardar."})
        return response(500, {"error": "No se pudo hablar con la tabla", "detail": code})
    except Exception as error:
        print(error)
        return response(500, {"error": str(error)})
