"use strict";
// Only the OUTER window changes. Both original BoxedWine canvases stay together.
(() => {
  const byId = id => document.getElementById(id);
  const game=byId("game"), stage=byId("stage"), crop=byId("crop"), strip=byId("strip");
  const view=byId("view"), state=byId("state"), clock=byId("time");
  const prefs = new URLSearchParams(location.search);
  const launch = new URLSearchParams({
    root:"TinyCore15Wine11.0-web.zip", app:"chipper.zip", p:"chipper.exe",
    auto:"true", "wine-override":"nomono", rootBase:"../data/", appBase:"../data/",
    storage:prefs.get("fresh")==="1" ? "memory" : "indexeddb",
    audioFreq:"22050",audioBackend:prefs.get("audio")==="sdl" ? "sdl" : "auto"
  });
  const url = new URL("st-jit/boxedwine.html", location.href);
  url.search = launch;
  const start = performance.now();
  let raw = prefs.get("view")==="original", hasPicture=false, doc=null, raf=0, monitor=0;
  const setText = (el, val) => { if (el.textContent !== val) el.textContent=val; };
  const style = (el,key,val) => { if (el.style[key]!==val) el.style[key]=val; };
  function showNote(text,bad=false) {
    strip.classList.toggle("problem",bad);
    strip.hidden=hasPicture && !raw && !bad;
    setText(state,text);
  }
  if (location.protocol==="file:") {
    showNote("Open PLAY-CHIPPER.cmd from the extracted folder to start the server.",true);
    view.hidden=clock.hidden=stage.hidden=true;
    return;
  }
  function layout() {
    raf=0;
    const w=stage.clientWidth,h=stage.clientHeight;
    if(!w || !h) return;
    // Reserve space for the unmodified player's controls and console offscreen.
    const logicalW=raw?w:Math.max(1024,Math.min(1920,w));
    const logicalH=raw?h:Math.max(940,Math.min(1580,h+360));
    style(game,"width",logicalW+"px");
    style(game,"height",logicalH+"px");
    const box=doc?.getElementById("canvas")?.getBoundingClientRect();
    if(!raw && box && box.width>0 && box.height>0) {
      const z=Math.min(w/box.width,h/box.height);
      style(crop,"width",box.width*z+"px");
      style(crop,"height",box.height*z+"px");
      style(game,"transform","matrix("+[z,0,0,z,-box.x*z,-box.y*z].join(",")+")");
    } else {
      style(crop,"width","100%");
      style(crop,"height","100%");
      style(game,"width",w+"px");
      style(game,"height",h+"px");
      style(game,"transform","none");
    }
  }
  function requestLayout() { if(!raf) raf=requestAnimationFrame(layout); }
  function setMode(original) {
    raw=original;
    setText(view,raw?"Game only":"Original view");
    const k=document.createElement("kbd");k.textContent="F8";view.append(" ",k);
    strip.hidden=hasPicture&&!raw;
    if(hasPicture) showNote("Original player");
    requestLayout();
  }
  function toggle() {
    setMode(!raw);
    game.focus({preventScroll:true});
  }
  function hotkey(e) {
    if(e.key!=="F8") return;
    e.preventDefault();e.stopPropagation();
    if(!e.repeat) toggle();
  }
  window.addEventListener("keydown",hotkey,true);
  view.addEventListener("click",toggle);
  window.addEventListener("resize",requestLayout);
  const sizeWatch=new ResizeObserver(requestLayout);
  sizeWatch.observe(stage);
  // Sample a tiny thumbnail locally until the first visible frame. No captures
  // are saved or sent, and no rendering context is requested from the game.
  const probe=document.createElement("canvas");
  probe.width=64; probe.height=40;
  const ctx=probe.getContext("2d",{willReadFrequently:true});
  function visiblePicture() {
    if(!ctx) return false;
    try {
      ctx.fillStyle="#000";ctx.fillRect(0,0,64,40);
      for(const c of doc.querySelectorAll("#dropzone canvas")){
        if(!c.width || !c.height || !c.getClientRects().length) continue;
        ctx.drawImage(c,0,0,64,40);
      }
      const bytes=ctx.getImageData(0,0,64,40).data;
      let lo=765,hi=0;
      for(let i=0;i<bytes.length;i+=4){
        const v=bytes[i]+bytes[i+1]+bytes[i+2]; lo=Math.min(lo,v);hi=Math.max(hi,v);
      }
      return hi-lo>20;
    } catch { return false; }
  }
  function tick() {
    const seconds=Math.floor((performance.now()-start)/1000);
    setText(clock,Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0"));
    if (!doc) {
      if(seconds>20) showNote("Still waiting for the player. Keep the server window open.",true);
      return;
    }
    const status=doc.getElementById("status")?.textContent?.trim()||"";
    const output=doc.getElementById("output")?.value||"";
    if (/unable|exception|error|failed|abort/i.test(status)) {
      showNote(status.slice(0,160),true);
      return;
    }
    if (visiblePicture()) {
      hasPicture=true;
      showNote(raw?"Original player":"Game screen");
      clearInterval(monitor);
      requestLayout();
      return;
    }
    if(seconds>90) showNote("Waiting for a picture. Press F8 to check the player.");
    else if (/Launching |Starting \.\.\.|BoxedWine build timestamp/i.test(output)) showNote("Starting Chipper. First launch can take a few minutes.");
    else showNote(status || "Starting Wine…");
    requestLayout();
  }
  game.addEventListener("load",()=>{
    if(game.contentWindow.location.href==="about:blank") return;
    doc=game.contentDocument;
    const canvas=doc?.getElementById("canvas");
    if(!canvas){
      clearInterval(monitor);setMode(true);
      showNote("The player could not load. Reopen PLAY-CHIPPER.cmd.",true);
      return;
    }
    // The original back link points at the launcher. Keep it from nesting
    // a second copy of the game in this frame when the controls are visible.
    doc.querySelector?.(".nitro-back")?.addEventListener("click", event => {
      event.preventDefault();
      setMode(false);
      game.focus({preventScroll:true});
    });
    game.contentWindow.addEventListener("keydown",hotkey,true);
    for(const el of [canvas,...doc.querySelectorAll("#loading,#controls,#dropzone,#console,.emscripten_border")]) sizeWatch.observe(el);
    tick();
    game.focus({preventScroll:true});
  });
  setMode(raw);
  monitor=setInterval(tick,600);
  game.src=url.href;
})();
