from pathlib import Path
import shutil
root=Path(__file__).resolve().parent
css='''<style id="nitro-game-only">
html,body{margin:0!important;padding:0!important;width:100%!important;height:100%!important;overflow:hidden!important;background:#000!important}
#app,#dropzone,.emscripten_border{position:relative!important;width:100%!important;height:100%!important;max-width:none!important;margin:0!important;padding:0!important;border:0!important;background:#000!important}
#controls,#console,body>hr,#app>hr{display:none!important}
#canvas,#boxedwine-webgl-canvas-0{max-width:100%!important;max-height:100%!important;object-fit:contain!important;margin:auto!important;border:0!important}
#loading{z-index:50!important;position:fixed!important;inset:0!important;background:#080a10!important;display:flex;flex-direction:column;align-items:center;justify-content:center}
#loading[style*="display: none"],#loading[style*="display:none"]{display:none!important}
</style>'''
for name in ('st-jit','st'):
 p=Path.cwd()/name/'boxedwine.html'
 if not p.is_file():print('SKIP',p);continue
 s=p.read_text(encoding='utf-8')
 if 'id="nitro-game-only"' in s:print('Already patched',p);continue
 shutil.copy2(p,p.with_suffix('.html.bak'))
 s=s.replace('</head>',css+'</head>',1)
 s=s.replace('<input id=showConsole type=checkbox checked','<input id=showConsole type=checkbox')
 p.write_text(s,encoding='utf-8')
 print('PATCHED',p)
