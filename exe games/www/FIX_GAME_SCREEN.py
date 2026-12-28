from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parent
if not (root / "st-jit" / "boxedwine.html").exists():
    print("Place this script inside your original www folder, beside st-jit.")
    sys.exit(1)

css = """
<style id="nitro-auto-screen-style">
html,body{margin:0!important;padding:0!important;width:100%!important;height:100%!important;overflow:hidden!important;background:#000!important}
body{display:block!important}
#app,#dropzone,.emscripten_border{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;border:0!important;background:#000!important}
#controls,#console,#app>hr{display:none!important}
#canvas,#boxedwine-webgl-canvas-0{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;margin:0!important;padding:0!important;border:0!important;object-fit:fill!important}
#loading{z-index:100!important;position:fixed!important;inset:0!important;background:#0b0e15!important}
</style>
"""
# The runtime still owns the canvas pixel resolution. CSS stretches its display
# to the viewport, so some games may look distorted if their aspect ratio differs.
for folder in ("st-jit","st"):
    p=root/folder/"boxedwine.html"
    if not p.exists():
        print("Skipped:",p)
        continue
    s=p.read_text(encoding="utf-8")
    marker='id="nitro-auto-screen-style"'
    if marker in s:
        print("Already patched:",p)
        continue
    backup=p.with_name("boxedwine.html.before-nitro-auto-screen")
    if not backup.exists():
        shutil.copy2(p,backup)
    # Remove previous custom patch, if present, to avoid conflicting styles.
    import re
    s=re.sub(r'<style id="nitro-game-only">.*?</style>', '', s, flags=re.S)
    s=s.replace("</head>",css+"</head>",1)
    s=s.replace("id=showConsole type=checkbox checked","id=showConsole type=checkbox")
    p.write_text(s,encoding="utf-8")
    print("Updated:",p)
print("Done. Restart your server and hard-refresh.")
