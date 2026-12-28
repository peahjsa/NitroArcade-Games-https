(function () {
  const controls = document.getElementById("controls");
  const back = document.createElement("a");
  back.className = "nitro-back";
  back.href = "../";
  back.textContent = "← NitroEXE";
  const full = document.createElement("button");
  full.textContent = "Fullscreen";
  full.type = "button";
  full.addEventListener("click", async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.getElementById("dropzone").requestFullscreen();
      document.getElementById("canvas").focus();
    } catch (e) { console.warn("Fullscreen:", e); }
  });
  const help = document.createElement("span");
  help.id = "nitro-help";
  help.textContent = "First boot may take a minute or longer.";
  controls.prepend(back, full);
  controls.append(help);
})();
