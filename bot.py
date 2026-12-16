import os
import discord
import datetime
import base64
from datetime import datetime, timedelta, timezone
import asyncio
import json
import urllib.parse
import urllib.request
import aiohttp
import time
import urllib.error
import csv
import io
from discord import app_commands
from discord.ext import tasks
from zoneinfo import ZoneInfo
from collections import Counter
from pathlib import Path
from dotenv import load_dotenv
from aiohttp import web

load_dotenv()

import re

TOKEN = os.getenv('TOKEN')
API_KEY = os.getenv('API_KEY')
GUILD = discord.Object(id = int (os.getenv('GUILD_ID')))
ADMIN_ROLE = os.getenv('ADMIN_ROLE_ID')
API_URL = "https://soccer.highlightly.net"
ESTADOS_PROGRAMADO = {"Not started"}
ARCHIVO_PARTIDOS = Path(__file__).with_name("matchesHeld.json")
ARCHIVO_CAMPEONES = Path(__file__).with_name("campeones.csv")
GITHUB_TOKEN = os.getenv('REPO_ACCESS')
REPO_CAMP_ACCESS = os.getenv("REPO_CAMP_ACCESS")
DATA_CAMP_PATH = os.getenv("DATA_PATH", "campeones.csv")
DATA_REPO_CAMP = os.getenv("DATA_REPO_CAMP")
COLUMNAS_CAMP = ["NombreDelRol", "LastCrowning", "DaysOnTop", "Crownings"]
FORMATOS_FECHA = ("%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d")
URL_CAMP = f"https://api.github.com/repos/{DATA_REPO_CAMP}/contents/{DATA_CAMP_PATH}"
DATA_REPO = os.getenv('DATA_REPO')
DATA_PATH = os.getenv('DATA_PATH','matchesHeld.json')
URL_DATOS = f"https://api.github.com/repos/{DATA_REPO}/contents/{DATA_PATH}"
HEADERS_GITHUB = {
    "Authorization" : f"Bearer {GITHUB_TOKEN}",
    "Accept" : "application/vnd.github+json",
    "X-GitHub-Api-Version" : "2022-11-28",
    "User-Agent" : "pasion-extranjera-bot",
}
HEADERS_CAMP = {
    "Authorization" : f"Bearer {REPO_CAMP_ACCESS}",
    "Accept" : "application/vnd.github+json",
    "X-GitHub-Api-Version" : "2022-11-28",
    "User-Agent" : "pasion-extranjera-bot",
}
HEADERS_CAMP_JSON = {**HEADERS_CAMP, "Accept": "application/vnd.github+json"}
TIMEOUT_GITHUB = aiohttp.ClientTimeout(total = 20)
HORAS_VENTANA = 120
ARCHIVO_LOCK = asyncio.Lock()
HORAS_APERTURA = 48
HORAS_BORRADO = 48
FINALIZADOS = {"Finished", "Finished after extra time", "Finished after penalties", "Awarded"}
PATRON_MARCADOR = re.compile(r"(\d+)\s*-\s*(\d+)")

competitionDic : dict = {
    "laligaES" : 119924,
    "serieaIT" : 115669,
    "premierleagueEN" : 33973,
    "ucl" : 2486,
    "el" : 3337,
    "bundesligaGE" : 67162,
    "superligTU" : 173537,
    "ligueoneFR" : 52695,
    "cl" : 722432,
    "coppaItalia" : 117371,
    "CopaDelRey" : 122477,
    "FAcup" : 39079
}

teamsDic : dict = {
    "Sevilla" : "Sevilla FC",
    "Valencia" : "Valencia",
    "Everton" : "Everton",
    "Chelsea" : "Chelsea",
    "Alaves" : "Alavés",
    "Espanyol" : "Espanyol",
    "Roma" : "AS Roma",
    "Betis" : "Real Betis",
    "Galatasaray" : "Galatasaray",
    "Besiktas" : "Besiktas",
    "Newcastle" : "Newcastle United",
    "Manchester United" : "Manchester United",
    "Hull City" : "Hull City",
    "Arsenal" : "Arsenal",
    "Aston Villa" : "Aston Villa",
    "Atletico de Madrid" : "Atlético Madrid",
    "Liverpool" : "Liverpool",
    "Inter" : "Inter",
    "Milan" : "AC Milan",
    "Como" : "Como",
    "Fulham" : "Fulham",
    "Lecce" : "Lecce",
    "Nottingham Forest" : "Nottingham Forest",
    "Getafe" : "Getafe",
    "Barcelona" : "Barcelona",
    "Real Madrid" : "Real Madrid",
    "Real Sociedad" : "Real Sociedad",
    "Celta de Vigo" : "Celta de Vigo",
    "Elche" : "Elche",
    "Malaga" : "Malaga",
    "Depor" : "Deportivo La Coruña",
    "Osasuna" : "Osasuna",
    "Rayo Vallecano" : "Rayo Vallecano",
    "Villarreal" : "Villarreal",
    "Levante" : "Levante",
    "Athletic" : "Athletic Club",
    "Racing de Santander" : "Racing Santander",
    "Manchester City" : "Manchester City",
    "Brighton" : "Brighton",
    "Leeds" : "Leeds",
    "Bournemouth" : "Bournemouth",
    "Brentford" : "Brentford",
    "Spurs" : "Tottenham",
    "Coventry" : "Coventry City",
    "Ipswich" : "Ipswich",
    "Crystal Palace" : "Crystal Palace",
    "Sunderland" : "Sunderland",
    "Lazio" : "Lazio",
    "Juventus" : "Juventus",
    "Frosinone" : "Frosinone",
    "Bologna" : "Bologna",
    "Napoli" : "Napoli",
    "Atalanta" : "Atalanta",
    "Genoa" : "Genoa",
    "Cagliari" : "Cagliari",
    "Torino" : "Torino",
    "Monza" : "Monza",
    "Fiorentina" : "Fiorentina",
    "Parma" : "Parma",
    "Venezia" : "Venezia",
    "Sassuolo" : "Sassuolo",
    "Udinese" : "Udinese"
}

serverCompetitionDic : dict = {
    "Premier League" : "Premier League 🏴󠁧󠁢󠁥󠁮󠁧󠁿",
    "La Liga" : "La Liga 🇪🇸",
    "Serie A" : "Serie A 🇮🇹",
    "UEFA Champions League" : "Champion's League 🇪🇺",
    "UEFA Europa League" : "Europa League 🇪🇺",
    "Bundesliga" : "Bundesliga 🇩🇪",
    "Ligue 1" : "Ligue 1🇫🇷",
    "Süper Lig" : "Süper Lig🇹🇷",
    "UEFA Europa Conference League" : "Conference League 🇪🇺",
    "Copa del Rey" : "Copa del Rey🇪🇸",
    "Coppa Italia" : "Coppa Italia 🇮🇹",
    "FA Cup" : "FA Cup 🏴󠁧󠁢󠁥󠁮󠁧󠁿"
}

async def procesarCanales(guild: discord.Guild) -> str:
    ahora = datetime.now(timezone.utc)
    creados = borrados = activos = esperando = 0
    problemas: list[str] = []
    async with ARCHIVO_LOCK:
        partidos, sha = await readMatches()
        for clave, fila in list(partidos.items()):
            kickoff = datetime.fromisoformat(fila["kickoff"])
            canales = fila.get("canales")
            titulo = f"{fila['local']} vs {fila['visitante']}"
            if ahora >= kickoff + timedelta(hours = HORAS_BORRADO):
                ids = ([canales["foro"]] + canales["voces"]) if canales else []
                if await deleteChannels(guild, ids):
                    del partidos[clave]
                    sha = await recordMatches(partidos, sha)
                    borrados += 1
                else:
                    problemas.append(f"{titulo}: no pude borrar todos los canales (se reintenta en la próxima)")
            elif canales:
                activos += 1
            elif kickoff - ahora <= timedelta(hours = HORAS_APERTURA):
                try:
                    fila["canales"] = await crearCanalesPartido(guild, fila)
                except (discord.HTTPException, LookupError) as e:
                    problemas.append(f"{titulo}: {e}")
                    continue
                try:
                    sha = await recordMatches(partidos, sha)
                    creados += 1
                except aiohttp.ClientError as e:
                    await deleteChannels(guild, [fila["canales"]["foro"]] + fila["canales"]["voces"])
                    del fila["canales"]
                    problemas.append(f"{titulo}: no pude guardar en GitHub ({e})")
            else:
                esperando += 1
    resumen = (f"Canales creados: {creados} | Partidos borrados: {borrados} | "
               f"Con canales activos: {activos} | Esperando: {esperando}")
    if problemas:
        resumen += "\n**Problemas:**\n" + "\n".join(f"- {p}" for p in problemas)
    return resumen

async def crearCanalesPartido(guild: discord.Guild, fila: dict) -> dict:
    Aficionado = discord.utils.get(guild.roles, name = "Aficionado")
    nombreCategoria = serverCompetitionDic.get(fila["competicion"])
    categoria = discord.utils.get(guild.categories, name = nombreCategoria) if nombreCategoria else None
    if categoria is None:
        raise LookupError(f"no encuentro la categoría de '{fila['competicion']}'")
    rolesEquipo = [r for r in (discord.utils.get(guild.roles, name = n) for n in fila["roles"]) if r]
    if not rolesEquipo:
        raise LookupError(f"no encuentro los roles {fila['roles']}")
    rolAdmin = discord.utils.get(guild.roles, name = "Chiqui Mafia")
    rolCampeon = discord.utils.get(guild.roles, name = "CAMPEON")
    permisosBot = discord.PermissionOverwrite(view_channel = True, manage_channels = True)
    overwritesForo = {guild.default_role: discord.PermissionOverwrite(view_channel = False), guild.me: permisosBot}
    for rol in rolesEquipo + ([rolAdmin] if rolAdmin else []) + ([rolCampeon] if rolCampeon else []):
        overwritesForo[rol] = discord.PermissionOverwrite(view_channel = True, read_message_history = True, add_reactions = True, create_public_threads = True, send_messages_in_threads = True)
    creados: list[int] = []
    try:
        foro = await guild.create_forum(
            name = f"{fila['local']} vs {fila['visitante']}",
            category = categoria,
            topic = fila["competicion"],
            overwrites = overwritesForo,
            reason = "Canales de partido",
        )
        creados.append(foro.id)

        voces: list[int] = []
        for rol in rolesEquipo:
            overwritesForo[rol] = discord.PermissionOverwrite(view_channel = True, read_message_history = True, add_reactions = True,create_public_threads = True, send_messages_in_threads = True,mention_everyone = False)
            voz = await guild.create_voice_channel(
                name = rol.name,
                category = categoria,
                overwrites = {
                    guild.default_role: discord.PermissionOverwrite(view_channel = False, connect = False),
                    guild.me: permisosBot,
                    rol: discord.PermissionOverwrite(view_channel = True, connect = True, speak = True, mention_everyone = False),
                    Aficionado : discord.PermissionOverwrite(view_channel = False)
                },
                reason = "Canales de partido",
            )
        if Aficionado:
            overwritesForo[Aficionado] = discord.PermissionOverwrite(mention_everyone = False)
        creados.append(voz.id)
        voces.append(voz.id)
    except Exception:
        await deleteChannels(guild, creados)
        raise
    return {"foro": foro.id, "voces": voces}

async def deleteChannels(guild: discord.Guild, ids: list[int]):
    done = True
    for canalId in ids:
        canal = guild.get_channel(canalId)
        if canal is None:
            continue
        try:
            await canal.delete(reason = "Partido finalizado")
        except discord.NotFound:
            pass
        except discord.HTTPException as error:
            print(f"No pude borrar el canal {canalId}: {error!r}")
            done = False
    return done

def currentSeason() -> int:
    today = datetime.now()
    return today.year if today.month >= 7 else today.year - 1

def pedirIds(ruta: str, reintentos: int = 3, **params) -> dict:
    url = f"https://soccer.highlightly.net/{ruta}?{urllib.parse.urlencode(params)}"
    for intento in range(1, reintentos + 1):
        inicio = time.monotonic()
        try:
            request = urllib.request.Request(url, headers={"x-rapidapi-key": API_KEY})
            with urllib.request.urlopen(request, timeout = 20) as response:
                cuota = {k: v for k, v in response.headers.items()
                         if k.lower().startswith("x-ratelimit")}
                datos = json.load(response)
            print(f"  OK {ruta} {params} {time.monotonic() - inicio:.1f}s {cuota}")
            return datos
        except urllib.error.HTTPError as error:
            print(f"  HTTP {error.code} en {ruta} {params}: {error.read()[:200]!r}")
            raise
        except (TimeoutError, urllib.error.URLError) as error:
            print(f"  FALLÓ {ruta} {params} (intento {intento}) tras "
                  f"{time.monotonic() - inicio:.1f}s: {error!r}")
            time.sleep(2 * intento)
    raise RuntimeError(f"Sin respuesta de {ruta} {params} tras {reintentos} intentos")

def requestCompetitionCalendar(MaxHoursAhead: int, competitionId: int) -> list[dict]:
    zona = ZoneInfo("America/Argentina/Buenos_Aires")
    nuestros = {nombre.casefold().strip() for nombre in teamsDic.values()}

    ahora = datetime.now(timezone.utc)
    limite = ahora + timedelta(hours=MaxHoursAhead)

    # 1) Pedir la temporada completa, página por página
    partidos: list[dict] = []
    total = 0
    offset = 0
    for _ in range(15):
        data = pedirIds("matches", leagueId = competitionId, season = currentSeason(), limit = 100, offset = offset)
        pagina = data.get("data", [])
        total = data.get("pagination", {}).get("totalCount", 0)
        partidos.extend(pagina)
        offset += len(pagina)
        if not pagina or offset >= total:
            break

    # 2) Quedarse con los partidos de nuestros clubes dentro de la ventana
    tabla: list[dict] = []
    fechas: list[datetime] = []
    for p in partidos:
        if not p.get("date"):
            continue
        fecha = datetime.fromisoformat(p["date"].replace("Z", "+00:00"))
        if fecha.tzinfo is None:
            fecha = fecha.replace(tzinfo = timezone.utc)
        fechas.append(fecha)

        local = (p.get("homeTeam") or {}).get("name", "")
        visitante = (p.get("awayTeam") or {}).get("name", "")
        if (local.casefold().strip() not in nuestros
                and visitante.casefold().strip() not in nuestros):
            continue
        if (p.get("state") or {}).get("description") not in ESTADOS_PROGRAMADO:
            continue
        if not (ahora <= fecha <= limite):
            continue

        tabla.append({
            "id": p.get("id"),
            "competicion": (p.get("league") or {}).get("name", str(competitionId)),
            "ronda": p.get("round", ""),
            "fecha": fecha,
            "local": local,
            "visitante": visitante,
        })

    tabla.sort(key = lambda fila: fila["fecha"])
    return tabla

async def readMatches() -> tuple[dict, str | None]:
    async with aiohttp.ClientSession(headers = HEADERS_GITHUB, timeout = TIMEOUT_GITHUB) as session:
        async with session.get(URL_DATOS) as response:
            if response.status == 404:
                return {}, None
            response.raise_for_status()
            info = await response.json()
    texto = base64.b64decode(info["content"]).decode("utf-8")
    return (json.loads(texto) if texto.strip() else {}), info["sha"]

async def nextMatch(equipo: str) -> list | None:
    clave = equipo.casefold().strip()
    partidos, _ = await readMatches()
    ahora = datetime.now(timezone.utc)
    proximos = []
    for fila in partidos.values():
        kickoff = datetime.fromisoformat(fila["kickoff"])
        if kickoff <= ahora:
            continue
        if clave in (fila["local"].casefold().strip(), fila["visitante"].casefold().strip()):
            proximos.append((kickoff, fila))
    if not proximos:
        return None
    kickoff, fila = min(proximos, key = lambda x: x[0])
    return [fila["local"], fila["visitante"], fila["competicion"], f"<t:{int(kickoff.timestamp())}:F>"]

async def recordMatches(partidos: dict, sha: str | None) -> str:
    contenido = json.dumps(partidos, ensure_ascii = False, indent = 2).encode("utf-8")
    cuerpo = {
        "message" : "mas partidos gatoooo",
        "content" : base64.b64encode(contenido).decode("ascii"),
    }
    if sha:
        cuerpo["sha"] = sha
    async with aiohttp.ClientSession(headers = HEADERS_GITHUB, timeout = TIMEOUT_GITHUB) as session:
        async with session.put(URL_DATOS, json = cuerpo) as response:
            response.raise_for_status()
            return (await response.json())["content"]["sha"]

async def autocompletar(interaction : discord.Interaction, equipo : str):
    return [
        app_commands.Choice(name = v, value = v)
        for v in dict.fromkeys(teamsDic.values())
        if equipo.casefold() in v.casefold()
    ][:25]

def parsearMarcador(texto: str | None) -> tuple[int, int] | None:
    m = PATRON_MARCADOR.search(texto or "")
    return (int(m.group(1)), int(m.group(2))) if m else None

def parsearFecha(texto: str) -> datetime | None:
    texto = texto.strip()
    fecha = None
    try:
        fecha = datetime.fromisoformat(texto)
    except ValueError:
        for formato in FORMATOS_FECHA:
            try:
                fecha = datetime.strptime(texto, formato)
                break
            except ValueError:
                continue
    if fecha is not None and fecha.tzinfo is not None:  # que todas sean comparables entre sí
        fecha = fecha.astimezone(timezone.utc).replace(tzinfo = None)
    return fecha

async def getLastMatches(team: str) -> list[int]:
    nombreApi = teamsDic.get(team)
    if nombreApi is None:
        raise ValueError(f"{team}!! no está en teamsDic")
    clave = nombreApi.casefold().strip()
    partidos, _ = await readMatches()
    limite = datetime.now(timezone.utc) - timedelta(hours = 5)
    pasados = []
    for fila in partidos.values():
        kickoff = datetime.fromisoformat(fila["kickoff"])
        if kickoff > limite:
            continue
        if clave in (fila["local"].casefold().strip(), fila["visitante"].casefold().strip()):
            pasados.append((kickoff, fila["matchId"]))
    pasados.sort(key = lambda x: x[0], reverse = True)
    return [matchId for _, matchId in pasados]

FINALIZADOS = {"Finished", "Finished after extra time", "Finished after penalties", "Awarded"}
PATRON_MARCADOR = re.compile(r"(\d+)\s*-\s*(\d+)")


def parsearMarcador(texto: str | None) -> tuple[int, int] | None:
    m = PATRON_MARCADOR.search(texto or "")
    return (int(m.group(1)), int(m.group(2))) if m else None


async def analyseResults(matches: list, team: str):
    nombreApi = teamsDic.get(team)
    if nombreApi is None:
        raise ValueError(f"{team}!! no está en teamsDic")
    propio = nombreApi.casefold().strip()
    rolPorNombreApi = {api.casefold().strip(): rol for rol, api in teamsDic.items()}
    for matchId in matches:
        datos = await asyncio.to_thread(pedirIds, f"matches/{matchId}")
        partido = datos[0] if isinstance(datos, list) and datos else datos
        if not isinstance(partido, dict):
            continue
        estado = partido.get("state") or {}
        if estado.get("description") not in FINALIZADOS:
            continue
        marcador = parsearMarcador((estado.get("score") or {}).get("current"))
        if marcador is None:
            continue
        local = partido["homeTeam"]["name"]
        visitante = partido["awayTeam"]["name"]
        golesLocal, golesVisitante = marcador
        penales = None
        if golesLocal > golesVisitante: ganador = local
        elif golesVisitante > golesLocal: ganador = visitante
        else:
            penales = parsearMarcador((estado.get("score") or {}).get("penalties"))
            if (estado.get("description") != "Finished after penalties" or penales is None or penales[0] == penales[1]):
                continue
            ganador = local if penales[0] > penales[1] else visitante
        participantes = {local.casefold().strip(), visitante.casefold().strip()}
        if propio not in participantes or ganador.casefold().strip() == propio:
            continue
        rolGanador = rolPorNombreApi.get(ganador.casefold().strip())
        if rolGanador is None:
            continue
        resultado = f"{local} {golesLocal} - {golesVisitante} {visitante}"
        if penales:
            resultado += f" ({penales[0]} - {penales[1]} en penales)"
        kickoff = datetime.fromisoformat(partido["date"].strip().strip('"').replace("Z", "+00:00"))
        return [rolGanador, resultado, f"<t:{int(kickoff.timestamp())}:F>"]
    return False

async def getChampion(teamName) -> list | None:
    async with aiohttp.ClientSession(headers = HEADERS_CAMP, timeout = TIMEOUT_GITHUB) as session:
        async with session.get(URL_CAMP) as response:
            response.raise_for_status()
            texto = (await response.read()).decode("utf-8-sig")
            data = json.loads(texto)
            text = base64.b64decode(data["content"]).decode("utf-8-sig")
            lector = csv.DictReader(io.StringIO(text), skipinitialspace = True)
            filas = [{k.strip(): (v or "").strip() for k, v in fila.items() if k} for fila in lector]
            buscado = teamName.casefold().strip()
            if buscado == "actual":
                candidatas = [(parsearFecha(f.get("LastCrowning", "")), f) for f in filas]
                candidatas = [(fecha, f) for fecha, f in candidatas if fecha is not None]
                if not candidatas:
                    return None
                fila = max(candidatas, key = lambda x: x[0])[1]
            else:
                fila = next((f for f in filas if f.get("NombreDelRol", "").casefold() == buscado), None)
                if fila is None:
                    return None
            return [fila.get(columna, "") for columna in COLUMNAS_CAMP]

def normalizarKickoff(kickoff) -> datetime:
    """Acepta un datetime, un texto ISO o el formato de Discord <t:UNIX:F>. Devuelve un datetime en UTC."""
    if isinstance(kickoff, str):
        m = re.fullmatch(r"<t:(\d+):\w>", kickoff.strip())
        if m:
            return datetime.fromtimestamp(int(m.group(1)), tz=timezone.utc)
        kickoff = datetime.fromisoformat(kickoff.strip().replace("Z", "+00:00"))
    if kickoff.tzinfo is None:
        kickoff = kickoff.replace(tzinfo=timezone.utc)  # sin zona horaria se asume UTC
    return kickoff.astimezone(timezone.utc)

def leerListaFechas(celda: str) -> list[str]:
    items = [x.strip().strip("'\"") for x in celda.strip().strip("[]").split(",")]
    return [x for x in items if x]

def escribirListaFechas(fechas: list[str]) -> str:
    return "[" + ", ".join(fechas) + "]"

async def writeNewChampion(teamByApi: str, kickoff) -> list[str]:
    rolPorNombreApi = {api.casefold().strip(): rol for rol, api in teamsDic.items()}
    rol = rolPorNombreApi.get(teamByApi.casefold().strip())
    if rol is None:
        raise ValueError(f"'{teamByApi}' no está integrado en teamsDic")
    nuevaFecha = normalizarKickoff(kickoff).isoformat()  # ej: 2026-12-20T20:00:00+00:00
    async with aiohttp.ClientSession(headers=HEADERS_CAMP_JSON, timeout=TIMEOUT_GITHUB) as session:
        for intento in range(2):
            # 1) Leer el CSV y su sha
            async with session.get(URL_CAMP) as resp:
                if resp.status == 404:
                    texto, sha = "", None
                else:
                    resp.raise_for_status()
                    info = await resp.json()
                    texto, sha = base64.b64decode(info["content"]).decode("utf-8-sig"), info["sha"]
            lector = csv.DictReader(io.StringIO(texto), skipinitialspace=True)
            columnas = [c.strip() for c in (lector.fieldnames or COLUMNAS_CAMP)]
            filas = [{(k or "").strip(): (v or "").strip() for k, v in f.items() if k} for f in lector]

            # 2) Modificar o agregar la fila del equipo
            fila = next((f for f in filas if f.get("NombreDelRol", "").casefold() == rol.casefold()), None)
            if fila is None:
                fila = dict.fromkeys(columnas, "")
                fila.update({"NombreDelRol": rol, "LastCrowning": nuevaFecha, "DaysOnTop": escribirListaFechas([nuevaFecha]), "Crownings": "1"})
                filas.append(fila)
            else:
                previas = leerListaFechas(fila.get("DaysOnTop", ""))
                if fila.get("LastCrowning") and fila["LastCrowning"] not in previas:
                    previas.append(fila["LastCrowning"])
                if nuevaFecha not in previas:
                    previas.append(nuevaFecha)
                    fila["Crownings"] = str(int(fila.get("Crownings") or 0) + 1)
                fila["DaysOnTop"] = escribirListaFechas(previas)
                fila["LastCrowning"] = nuevaFecha

            # 3) Escribir de vuelta
            salida = io.StringIO()
            escritor = csv.DictWriter(salida, fieldnames = columnas, lineterminator = "\n", extrasaction = "ignore", restval = "")
            escritor.writeheader()
            escritor.writerows(filas)
            cuerpo = {
                "message": f"Nuevo campeón: {rol}",
                "content": base64.b64encode(salida.getvalue().encode("utf-8")).decode("ascii"),
            }
            if sha:
                cuerpo["sha"] = sha
            async with session.put(URL_CAMP, json=cuerpo) as resp:
                if resp.status in (409, 422) and intento == 0:
                    continue
                resp.raise_for_status()
            return [fila.get(c, "") for c in COLUMNAS_CAMP]

async def updateChamp():
    hasChanged = False
    actual = await getChampion("actual")
    idsPartidos = await getLastMatches(actual[0])
    analisis = await analyseResults(idsPartidos, actual[0])
    if analisis:
        nuevoCampeon, score, kickoff = analisis
        fila = await writeNewChampion(teamsDic[nuevoCampeon], kickoff)
        hasChanged = True
    return hasChanged

async def getChampData() -> list[list] | None:
    headers = {**HEADERS_CAMP, "Accept": "application/vnd.github.raw+json"}
    async with aiohttp.ClientSession(headers=headers, timeout=TIMEOUT_GITHUB) as session:
        async with session.get(URL_CAMP) as response:
            response.raise_for_status()
            bruto = (await response.read()).decode("utf-8-sig")
    lector = csv.DictReader(io.StringIO(bruto), skipinitialspace = True)
    filas = []
    for fila in lector:
        fila = {k.strip(): (v or "").strip() for k, v in fila.items() if k}
        if any(fila.values()):
            filas.append([fila.get(columna, "") for columna in COLUMNAS_CAMP])
    return filas or None

async def responder(request):
    return web.Response(text = "ok")

async def iniciarServidorWeb():
    app = web.Application()
    app.add_routes([web.get("/", responder)])
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", "10000"))).start()

class freakyTapia(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        super().__init__(intents = intents)
        self.tree = app_commands.CommandTree(self)
    async def setup_hook(self):
        await iniciarServidorWeb()
        self.tree.copy_global_to(guild = GUILD)
        await self.tree.sync(guild = GUILD)
bot = freakyTapia()

roleInputsArchetype = re.compile(r"\(\s*([^,()]+?)\s*,\s*#?([0-9a-fA-F]{6})\s*\)")
@bot.tree.command(name = 'crearroles', description = 'recibe una tabla de tuplas (nombreDelRol, #hexColour)')
@app_commands.describe(lista = "Ej: [(Riber, #009921), (Arsenal, #212243)]")
@app_commands.guild_only()
@app_commands.checks.has_role("Chiqui Mafia")
@app_commands.checks.has_role("API")
async def crearRoles(interaction: discord.Interaction, lista : str):
    pairs = roleInputsArchetype.findall(lista)
    if not pairs:
        await interaction.response.send_message("No se pudo leer la lista w", ephemeral = True)
        return
    if len(pairs) > 25:
        await interaction.response.send_message("Maximo 25 roles por comando w", ephemeral = True)
        return
    await interaction.response.defer(ephemeral = True)
    guild = interaction.guild
    created, skipped, failed = [], [], []
    for roleName, hex in pairs:
        if discord.utils.get(guild.roles, name = roleName):
            skipped.append(roleName)
            continue
        try:
            role = await guild.create_role(name = roleName, colour = discord.Colour(int(hex, 16)), hoist = True, mentionable = True)
            created.append(roleName)
        except discord.HTTPException as error:
            failed.append(f'{roleName} -> {error}.')
        message = []
        if created: message.append("**Created:**" + ", ".join(created))
        if skipped: message.append("**Already existed:**", + ", ".join(skipped))
        if failed: message.append("**Failed:**", + " ,".join(failed))
        await interaction.followup.send("\n".join(message), ephemeral = True)

@bot.tree.command(name = 'updatefixtures', description = 'recibe los codenames de las competiciones y actualiza sus partidos')
@app_commands.describe(competition = "Ej: laliga, premierleague, seriea")
@app_commands.choices(competition = [app_commands.Choice(name = k, value = k) for k in competitionDic])
@app_commands.guild_only()
@app_commands.checks.has_role("Chiqui Mafia")
@app_commands.checks.has_role("API")
async def updateFixture(interaction : discord.Interaction, competition : str):
    competitionId = competitionDic.get(competition)
    await interaction.response.defer(ephemeral = True)
    try:
        tabla = await asyncio.to_thread(requestCompetitionCalendar, HORAS_VENTANA, competitionId)
    except (RuntimeError, OSError) as error:
        print(f"Error consultando la API ({competition}): {error}")
        await interaction.followup.send("Bobooooo fijate la consolaaaa", ephemeral = False)
        return

    rolPorNombreApi = {nombre.casefold().strip(): rol for rol, nombre in teamsDic.items()}
    nuevos = repetidos = 0
    try:
        async with ARCHIVO_LOCK:
            partidos, sha = await readMatches()
            for fila in tabla:
                if fila["id"] is None:
                    continue
                clave = str(fila["id"])
                if clave in partidos:
                    repetidos += 1
                    continue
                roles = [
                    rolPorNombreApi[n.casefold().strip()]
                    for n in (fila["local"], fila["visitante"])
                    if n.casefold().strip() in rolPorNombreApi
                ]
                partidos[clave] = {
                    "matchId": fila["id"],
                    "kickoff": fila["fecha"].isoformat(),
                    "competicion": fila["competicion"],
                    "local": fila["local"],
                    "visitante": fila["visitante"],
                    "roles": roles,
                }
                nuevos += 1
            if nuevos:
                await recordMatches(partidos, sha)
    except aiohttp.ClientError as error:
        print(f"Error con GitHub: {error}")
        await interaction.followup.send(f"**Error GITHUB:** {error}", ephemeral = True)
        return
        
    await interaction.followup.send(f"**{competition}**: {len(tabla)} partidos de la competicion y de los clubes integrados en las próximas {HORAS_VENTANA} h. "
        f"Nuevos: {nuevos} | ya anotados: {repetidos}", ephemeral = False )

@bot.tree.command(name = 'updatechannels', description = 'crea y borra los canales de los partidos según su horario')
@app_commands.guild_only()
@app_commands.checks.has_role("Chiqui Mafia")
async def updateChannels(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral = True)
    try:
        resumen = await procesarCanales(interaction.guild)
    except aiohttp.ClientError as e:
        print(f"Error con GitHub: {e}")
        resumen = f"**ERROR GITHUB:** {e}"
    await interaction.followup.send(resumen, ephemeral = False)

@bot.tree.command(name = 'equipo', description = 'Escribe el nombre de tu club!')
@app_commands.describe(equipo = "Ej: Roma, Sevilla, Valencia")
@app_commands.autocomplete(equipo = autocompletar)
@app_commands.guild_only()
async def giveTeam(interaction: discord.Interaction, equipo : str):
    guild = interaction.guild
    await interaction.response.defer(ephemeral = True)
    if discord.utils.get(interaction.user.roles, name = "Aficionado") is None:
        if equipo in dict.fromkeys(teamsDic.values()):
            await interaction.user.add_roles(discord.utils.get(guild.roles, name = "Aficionado"), discord.utils.get(guild.roles, name = equipo), atomic = False)
            await interaction.followup.send(f"**{equipo}** agregado a tus roles! Ahora podras acceder a los canales exclusivos de tu equipo, revisalos!")
        else:
            await interaction.followup.send("**Equipo no encontrado**", ephemeral = True)
    else:
        await interaction.followup.send("**Ya tienes equipo**", ephemeral = True)

@bot.tree.command(name = 'proximopartido', description = 'devuelve el proximo partido del club')
@app_commands.describe(equipo = "Ej: Getafe, Brighton")
@app_commands.autocomplete(equipo = autocompletar)
@app_commands.checks.has_role("Aficionado")
@app_commands.guild_only()
async def getNextMatch(interaction : discord.Interaction, equipo : str):
    guild = interaction.guild
    await interaction.response.defer(ephemeral = False)
    if equipo in dict.fromkeys(teamsDic.values()):
        proximo = await nextMatch(equipo)
        if proximo:
            await interaction.followup.send(f"**PROXIMO PARTIDO:**    {proximo[0]} vs {proximo[1]}, {proximo[3]} por {proximo[2]}")
        else:
            await interaction.followup.send("**Sin proximos partidos registrados!**")
    else:
        await interaction.followup.send("**No encuentro tal equipo. Usa la lista de autocompletado**")

@bot.tree.command(name = 'actualizarcampeon', description = 'actualiza el campeon')
@app_commands.checks.has_role("Chiqui Mafia")
@app_commands.checks.has_role("API")
@app_commands.guild_only()
async def updateChampion(interaction : discord.Interaction):
    guild = interaction.guild
    await interaction.response.defer(ephemeral = False)
    rolCampeon = discord.utils.get(guild.roles, name = "CAMPEON")
    PodriaSerViejo = await getChampion("actual")
    new = await updateChamp()
    if new:
        campeon = await getChampion("actual")
        rolViejo = discord.utils.get(guild.roles, name = PodriaSerViejo[0])
        rolNuevo = discord.utils.get(guild.roles, name = campeon[0])
        async for miembro in guild.fetch_members(limit = None):
            if rolViejo in miembro.roles and rolCampeon in miembro.roles:
                await miembro.remove_roles(rolCampeon, reason = "ya no es campeon")
            if rolNuevo in miembro.roles and not (rolCampeon in miembro.roles):
                await miembro.add_roles(rolCampeon, reason = "es campeon!!")
        await interaction.followup.send(f"EL **NUEVO CAMPEON** es ||@{campeon[0]}||!!")
    else:
        rolActual = discord.utils.get(guild.roles, name = PodriaSerViejo[0])
        async for miembro in guild.fetch_members(limit = None):
            if rolActual in miembro.roles and not (rolCampeon in miembro.roles):
                await miembro.add_roles(rolCampeon, reason = "bro acordate q sos campeon")
            if not (rolActual in miembro.roles) and rolCampeon in miembro.roles:
                await miembro.remove_roles(rolCampeon, reason = "como habra pasao esto")
        await interaction.followup.send(f"El campeon no cambio! Sigue siendo {PodriaSerViejo[0]}")

@bot.tree.command(name = 'ranking', description = 'lista de campeones segun coronaciones o tiempo')
@app_commands.checks.has_role("Chiqui Mafia")
@app_commands.describe(criterio = "days / crownings")
@app_commands.choices(criterio = [app_commands.Choice(name = "days", value = "days"), app_commands.Choice(name = "crownings", value = "crownings")])
@app_commands.guild_only()
async def championTable(interaction : discord.Interaction, criterio : str):
    guild = interaction.guild
    await interaction.response.defer( ephemeral = False )
    if not criterio in ["days", "crownings"]:
        await interaction.followup.send("escribi bien FALOPEROOOOO")
    elif criterio == "crownings":
        message = ""
        for teamData in await getChampData():
            message = message + f", {teamData[0]}({teamData[-1]})"
        await interaction.followup.send("**LISTA DE CAMPEONES POR CANTIDAD DE CORONACIONES: **" + message[2:])
    else:
        message = ""
        def numeroComoTexto(dias: float) -> str:
            return f"{dias:.2f}".rstrip("0").rstrip(".")
        datos = []
        for teamData in await getChampData():
            datos.append([teamData[0], teamData[2]])
        print(datos, flush = True)
        fechasPorEquipo = [ [f for f in (parsearFecha(texto) for texto in equipo[1]) if f is not None] for equipo in datos]
        print(fechasPorEquipo, flush = True)
        for i in range(len(datos)):
            otras = [f for j, lista in enumerate(fechasPorEquipo) if j != i for f in lista]
            total = 0.0
            hayPresente = False
            for inicio in fechasPorEquipo[i]:
                siguientes = [f for f in otras if f > inicio]
                if siguientes:
                    total += (min(siguientes) - inicio).total_seconds() / 86400
                else:
                    hayPresente = True
            texto = numeroComoTexto(total)
            datos[i].append(texto + "+ Presente" if hayPresente else texto)
        for infoTeam in datos:
            message = message + f", {infoTeam[0]}({infoTeam[2]})"
        await interaction.followup.send("**LISTA DE CAMPEONES POR CANTIDAD DE DIAS CORONADO: **" + message[2:])

bot.run(TOKEN)
