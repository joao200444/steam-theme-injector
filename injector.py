import asyncio
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import websockets

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "core"))

from cdp import Session
from store_css import is_allowed, load_recolored

THEMES_DIR = BASE / "themes"
STORE_THEMES_DIR = BASE / "store"
SCRIPTS_DIR = BASE / "scripts"
STORE_BOOTSTRAP = BASE / "core" / "store_bootstrap.js"
STORE_SCROLLBAR = BASE / "core" / "store_scrollbar.js"
PORT = 8080
POLL_SECONDS = 1.0
WATCH_SECONDS = 0.5
DEBUG_FLAG = ".cef-enable-debugging"
BINDING_NAME = "msFetchCss"


def find_steam_dir():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            value, _ = winreg.QueryValueEx(key, "SteamPath")
            if value and Path(value).exists():
                return Path(value)
    except OSError:
        pass
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", "(Get-Process steam -ErrorAction SilentlyContinue | Select-Object -First 1).Path"],
        capture_output=True,
        text=True,
    )
    path = result.stdout.strip()
    if path:
        return Path(path).parent
    return None


def enable_debug_flag():
    steam_dir = find_steam_dir()
    if steam_dir is None:
        print("Nao encontrei a pasta da Steam. Crie manualmente um arquivo vazio chamado .cef-enable-debugging na pasta da Steam.")
        return
    flag = steam_dir / DEBUG_FLAG
    if not flag.exists():
        flag.touch()
    print(f"Flag de depuracao ativa em: {flag}")
    print("Feche a Steam completamente (Sair pela bandeja) e abra de novo. O injetor conecta sozinho.")


def read_files(directory, pattern):
    if not directory.exists():
        return []
    return [(f.name, f.read_text(encoding="utf-8")) for f in sorted(directory.glob(pattern))]


def build_payload(store):
    css_files = read_files(THEMES_DIR, "*.css")
    if store:
        css_files += read_files(STORE_THEMES_DIR, "*.css")
    css = "\n".join(text for _, text in css_files)
    scripts = []
    if store:
        scripts.append(STORE_BOOTSTRAP.read_text(encoding="utf-8"))
        scripts.append(STORE_SCROLLBAR.read_text(encoding="utf-8"))
    for name, text in read_files(SCRIPTS_DIR, "*.js"):
        scripts.append("try{\n" + text + "\n}catch(e){console.error('modsteam:" + name + "',e)}")
    style_part = (
        "(function(){"
        "var css=" + json.dumps(css) + ";"
        "function apply(){"
        "var root=document.head||document.documentElement;"
        "if(!root)return false;"
        "var el=document.getElementById('modsteam-style');"
        "if(!el){el=document.createElement('style');el.id='modsteam-style';root.appendChild(el);}"
        "el.textContent=css;"
        "return true;}"
        "if(!apply()){var o=new MutationObserver(function(){if(apply())o.disconnect();});o.observe(document,{childList:true,subtree:true});}"
        "document.addEventListener('DOMContentLoaded',apply);"
        "})();"
    )
    return style_part + "\n" + "\n".join(scripts)


def fetch_targets():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json", timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError):
        return None


async def apply_payload(session, payload, previous_identifier):
    if previous_identifier:
        await session.call("Page.removeScriptToEvaluateOnNewDocument", {"identifier": previous_identifier})
    added = await session.call("Page.addScriptToEvaluateOnNewDocument", {"source": payload})
    await session.call("Runtime.evaluate", {"expression": payload})
    return added.get("identifier")


async def serve_css(session, params):
    href = params.get("payload", "")
    css = await asyncio.to_thread(load_recolored, href)
    if css is None:
        return
    expression = "window.__msApplyCss(%s,%s)" % (json.dumps(href), json.dumps(css))
    request = {"expression": expression}
    if "executionContextId" in params:
        request["contextId"] = params["executionContextId"]
    try:
        await session.call("Runtime.evaluate", request)
    except Exception:
        return


async def watch_target(target):
    title = target.get("title") or target.get("id")
    if is_allowed(target.get("url", "")):
        return
    store = False
    holder = {}

    def on_event(message):
        params = message.get("params", {})
        if message.get("method") == "Runtime.bindingCalled" and params.get("name") == BINDING_NAME:
            asyncio.create_task(serve_css(holder["session"], params))

    try:
        async with websockets.connect(target["webSocketDebuggerUrl"], max_size=None) as ws:
            session = Session(ws, on_event)
            holder["session"] = session
            session.start()
            await session.call("Page.enable")
            if store:
                await session.call("Runtime.addBinding", {"name": BINDING_NAME})
                await session.call("Runtime.enable")
            payload = build_payload(store)
            identifier = await apply_payload(session, payload, None)
            print(f"Injetado em: {title}")
            while not session.closed.is_set():
                try:
                    await asyncio.wait_for(session.closed.wait(), WATCH_SECONDS)
                except asyncio.TimeoutError:
                    pass
                if session.closed.is_set():
                    break
                fresh = build_payload(store)
                if fresh != payload:
                    payload = fresh
                    identifier = await apply_payload(session, payload, identifier)
                    print(f"Atualizado em: {title}")
    except Exception as error:
        print(f"Erro em {title}: {error}")


async def main():
    running = {}
    warned = False
    while True:
        targets = await asyncio.to_thread(fetch_targets)
        if targets is None:
            if not warned:
                print(f"Steam sem depuracao na porta {PORT}.")
                enable_debug_flag()
                print("Aguardando a Steam abrir com depuracao...")
                warned = True
        else:
            warned = False
            live_ids = {t.get("id") for t in targets}
            for target in targets:
                target_id = target.get("id")
                if target.get("type") != "page" or "webSocketDebuggerUrl" not in target:
                    continue
                task = running.get(target_id)
                if task is None or task.done():
                    running[target_id] = asyncio.create_task(watch_target(target))
            for target_id in [k for k, t in running.items() if t.done() and k not in live_ids]:
                del running[target_id]
        await asyncio.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
