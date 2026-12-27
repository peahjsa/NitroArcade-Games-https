# Nitro EXE — HTTPS deployment preparation

This branch is a safe staging area. It does **not** change the live NitroArcade site.

## Required browser files
Copy the contents of the local `www/` folder into `nitro-exe/` in this repository, preserving:
- `index.html`, `assets/`, `st/`, `st-jit/`, `mt/`, `mt-jit/`, `licenses/`
- `data/TinyCore15Wine11.0-web.zip` (about 94 MB, close to GitHub's 100 MiB individual-file limit)
- Game archives: `chipper.zip` (~37 MB), `fnac3.zip` (~494 MB)

**Do not commit the ~494 MB FNAC 3 archive to Git.** GitHub Releases assets can hold it, but BoxedWine must be tested to see whether it can fetch archives cross-origin, handle redirects and range requests, or whether an alternative same-origin asset arrangement is needed. A GitHub Releases download URL is not guaranteed to be a working browser asset endpoint.

## GitHub Pages
Use `https://peahjsa.github.io/NitroArcade-Games-https/nitro-exe/` once the files are actually deployed. Embed it into NitroArcade only after direct HTTPS playback works.

## Current limitations
- GitHub Pages is static; Python and Windows executables cannot run on its server.
- Single-threaded BoxedWine builds are the first target. Multi-threaded builds need cross-origin isolation headers not normally supplied by GitHub Pages.
- GitHub Pages size/bandwidth limits and game distribution rights must be checked.
- This branch does not include the local engine or game files, and **is not yet playable**.
