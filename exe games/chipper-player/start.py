"""Read-only, loopback-only NitroEXE host. No changes to the existing installation."""
import http.client
import os
from pathlib import Path
import shutil
import socket
import sys
import threading
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parent
SITE = BASE / "www"
LOCAL = "127.0.0.1"
PREFIX = "/chipper-clean-v3/"
GAME = "chipper.zip"
WINE = "TinyCore15Wine11.0-web.zip"
# Locations shared for this installation. No disk-wide search.
KNOWN = (Path(r"J:\NitroEXE-Test (1)\NitroEXE-Test\www"),
         Path(r"J:\NitroEXE-Test\www"), Path(r"J:\NitroEXE-Test\NitroEXE-Test\www"))
CONTENT = {
    ".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8", ".wasm": "application/wasm",
    ".zip": "application/zip", ".svg": "image/svg+xml",
}
FILES = ("index.html", "screen.css", "screen.js", "mark.svg", "assets/player.js", "assets/player.css",
         "st-jit/boxedwine.html", "st-jit/boxedwine.css", "st-jit/fsfs.js",
         "st-jit/boxedwine-shell.js", "st-jit/boxedwine.js", "st-jit/boxedwine.wasm",
         "data/chipper-jit-modules.zip")

def location_for(path):
    p = Path(path).expanduser()
    if p.is_file():
        if p.name.lower() != GAME:
            raise ValueError("Select the folder containing chipper.zip, or chipper.zip itself.")
        p = p.parent
    for d in (p, p/"data", p/"www"/"data", p/"NitroEXE-Test"/"www"/"data"):
        if (d/GAME).is_file() and (d/WINE).is_file():
            return d.resolve()
    return None

def choose_data(given=""):
    if given:
        d = location_for(given)
        if d:
            return d
        raise ValueError("The chosen folder must have both " + GAME + " and " + WINE + ".")
    for folder in (SITE, BASE.parent, BASE.parent.parent, BASE.parent.parent.parent, *KNOWN):
        d = location_for(folder)
        if d:
            return d
    print("Choose your existing www/data/chipper.zip in the file picker.", flush=True)
    try:
        import tkinter
        from tkinter import filedialog
        window = tkinter.Tk()
        window.withdraw()
        window.attributes("-topmost", True)
        try:
            name = filedialog.askopenfilename(parent=window, title="Open NitroEXE / www / data / chipper.zip",
                                              filetypes=[("Chipper & Sons game archive", "chipper.zip"), ("ZIP", "*.zip")])
        finally:
            window.destroy()
    except Exception:
        name = input("Drag www/data/chipper.zip here and press Enter: ").strip().strip('"')
    if not name:
        raise ValueError("No file selected. Drag chipper.zip onto PLAY-CHIPPER.cmd to try again.")
    return choose_data(name)

def check_files(data):
    routes = {PREFIX+key: SITE/key for key in FILES}
    for name in FILES:
        if not (SITE/name).is_file() or (SITE/name).stat().st_size == 0:
            raise ValueError("Missing player file " + name + ". Extract the entire download to a new folder.")
    with (SITE/"st-jit"/"boxedwine.wasm").open("rb") as wasm:
        if wasm.read(4) != b"\x00asm":
            raise ValueError("Player engine is damaged. Extract the complete launcher again.")
    for key in ("st-jit/boxedwine.html", "st-jit/boxedwine.css", "assets/player.css"):
        source = (SITE/key).read_text(encoding="utf-8")
        if any(t in source for t in ("nitro-auto-screen-style", "nitro-game-only", "nitro-fullscreen-css", "nitro-game-fullscreen")):
            raise ValueError("The old screen patch is in the new folder. Extract this ZIP to a separate folder.")
    for filename in (GAME, WINE):
        f = data/filename
        try:
            with zipfile.ZipFile(f) as archive:
                if filename == GAME:
                    names = [n for n in archive.namelist() if n == "chipper.exe"]
                    if not names:
                        raise ValueError("chipper.zip needs chipper.exe inside. Select the copy made by NitroEXE.")
                    entry = archive.getinfo(names[0])
                    if entry.compress_type not in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED) or entry.flag_bits & 1:
                        raise ValueError("The game ZIP must use Store or Deflate, without a password.")
                    with archive.open(entry) as exe:
                        if exe.read(2) != b"MZ":
                            raise ValueError("The game ZIP does not contain a readable Windows program.")
                elif not any(n.endswith("/bin/wine") for n in archive.namelist()):
                    raise ValueError("Choose the Wine 11 archive included with NitroEXE.")
        except (OSError, zipfile.BadZipFile, RuntimeError, EOFError) as exc:
            raise ValueError("Cannot read " + filename + ". Check that the ZIP is complete.") from exc
        routes[PREFIX+"data/"+filename] = f
        print("OK    " + filename + "  (" + str(round(f.stat().st_size/1048576, 1)) + " MiB)", flush=True)
    return routes

class NitroServer(ThreadingHTTPServer):
    allow_reuse_address = False
    daemon_threads = True
    def server_bind(self):
        if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

class ReadOnly(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
    def do_GET(self):
        self.serve(True)
    def do_HEAD(self):
        self.serve(False)
    def serve(self, send_body):
        port = self.server.server_port
        if self.headers.get("Host", "").lower() not in (LOCAL+":"+str(port), "localhost:"+str(port)):
            self.send_error(403)
            return
        name = urlsplit(self.path).path
        if name == PREFIX.rstrip("/"):
            name = "/"
        if name == "/":
            self.send_response(302)
            self.send_header("Location", PREFIX)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        if name == PREFIX + "direct":
            self.send_response(302)
            self.send_header("Location", PREFIX+"st-jit/boxedwine.html?root="+WINE+
                             "&app=chipper.zip&p=chipper.exe&auto=true&wine-override=nomono"
                             "&rootBase=..%2Fdata%2F&appBase=..%2Fdata%2F"
                             "&storage=indexeddb&audioFreq=22050&audioBackend=auto")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        if name == PREFIX:
            name += "index.html"
        path = self.server.routes.get(name)
        if path is None:
            self.send_error(404)
            return
        try:
            f = path.open("rb")
        except OSError:
            self.send_error(404)
            return
        with f:
            self.send_response(200)
            self.send_header("Content-Type", CONTENT[path.suffix])
            self.send_header("Content-Length", str(os.fstat(f.fileno()).st_size))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            if send_body:
                try:
                    shutil.copyfileobj(f, self.wfile, 256*1024)
                except (ConnectionError, TimeoutError):
                    return

def make_server(routes, preferred=8123):
    for port in (preferred, 8124, 0):
        try:
            server = NitroServer((LOCAL, port), ReadOnly)
            server.routes = routes
            return server
        except OSError:
            if port == 0:
                raise

def ready(port, routes):
    for key in (PREFIX, PREFIX+"st-jit/boxedwine.wasm", PREFIX+"data/"+WINE, PREFIX+"data/"+GAME):
        conn = http.client.HTTPConnection(LOCAL, port, timeout=6)
        try:
            conn.request("HEAD", key)
            response = conn.getresponse()
            path = routes[key if key != PREFIX else PREFIX+"index.html"]
            if response.status != 200 or response.getheader("Content-Length") != str(path.stat().st_size):
                raise OSError("The local server could not check " + path.name)
            response.read()
        finally:
            conn.close()

def run(path="", open_browser=True):
    print("NITRO EXE   /   CHIPPER & SONS LUMBER CO.\nChecking your local game files...", flush=True)
    data = choose_data(path)
    routes = check_files(data)
    with make_server(routes) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            port = server.server_port
            ready(port, routes)
            url = "http://" + LOCAL + ":" + str(port) + PREFIX
            if port != 8123:
                print("Port 8123 is busy. This window uses a different save location.")
                print("Use port 8123 again for older saves. No old saves have been deleted.")
            print("\nGame link   " + url)
            print("If the frame has trouble, close the game tab, then open " + url + "direct")
            print("Keep this window open while playing. Press Ctrl+C here to stop.")
            print("Press F8 in the game to show or hide the original player.\n", flush=True)
            if open_browser:
                webbrowser.open_new_tab(url)
            while worker.is_alive():
                worker.join(0.6)
        finally:
            server.shutdown()

if __name__ == "__main__":
    try:
        run(sys.argv[1] if len(sys.argv) > 1 else "")
    except KeyboardInterrupt:
        print("Stopped.")
    except (OSError, ValueError, EOFError, zipfile.BadZipFile) as problem:
        print("\nCould not start. " + str(problem))
        raise SystemExit(1)
