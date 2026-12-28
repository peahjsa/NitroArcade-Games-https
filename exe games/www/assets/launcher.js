const notice = document.querySelector("#notice");
const fileProtocol = location.protocol === "file:";
if (fileProtocol || !window.WebAssembly || !window.crossOriginIsolated) {
  notice.hidden = false;
  notice.textContent = fileProtocol ? "Run START-WINDOWS.cmd instead of opening this HTML file directly." :
    !window.WebAssembly ? "Update your browser to use WebAssembly." :
    "This host is not cross-origin isolated. Only single-threaded engines are available.";
}
for (const card of document.querySelectorAll("[data-game]")) {
  const game = card.dataset.game, mode = card.querySelector(".mode"), freq = card.querySelector(".freq");
  const backend = card.querySelector(".backend"), play = card.querySelector(".play"), status = card.querySelector(".file-status");
  let ready = false;
  if (!window.crossOriginIsolated) for (const o of mode.options) if (o.value.startsWith("mt")) o.disabled = true;
  function update() {
    const params = new URLSearchParams({ root:"TinyCore15Wine11.0-web.zip", app:game+".zip", p:game+".exe",
      auto:"true", "wine-override":"nomono", rootBase:"../data/", appBase:"../data/", storage:"indexeddb", audioFreq:freq.value, audioBackend:backend.value });
    if (ready) {
      play.href = mode.value + "/boxedwine.html?" + params.toString();
      play.setAttribute("aria-disabled","false");
    } else { play.removeAttribute("href"); play.setAttribute("aria-disabled","true"); }
  }
  for (const el of [mode,freq,backend]) el.addEventListener("change", update);
  (async () => {
    if (fileProtocol) { status.textContent = "Start the Python server first."; return; }
    try {
      const res = await fetch("data/"+game+".zip", {method:"HEAD",cache:"no-store"});
      ready = res.ok && Number(res.headers.get("content-length")) > 22 && !!window.WebAssembly;
      status.textContent = ready ? "Game archive ready" : game==="fnac3" ? "Import your original EXE with IMPORT-FNAC3.cmd, then refresh." : "Game archive missing. Extract the entire ZIP.";
    } catch { status.textContent = "Could not check game archive."; }
    update();
  })();
}
