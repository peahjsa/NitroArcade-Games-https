NITROEXE TEST — CHIPPER + FNAC 3
================================

WINDOWS
1. Close the old NitroEXE Python server (Ctrl+C).
2. Extract the entire ZIP to a new folder.
3. Double-click START-WINDOWS.cmd. Python 3 is required.
4. Choose your original Five Nights at Candy's 3.exe when prompted.
   The importer checks that it matches the supplied executable exactly.
   Wait until the import finishes. The file is large.
5. Open http://127.0.0.1:8123/ if it does not open automatically.
6. Play Chipper or test FNAC 3. Keep the server window open.
   Leave only one game tab open at a time.
   First boot can take several minutes. Click inside the game for sound.

The Chipper archive and all four emulators are included.
FNAC 3's 487 MiB original EXE must be imported locally to avoid a second
huge download. It is not downloaded from any outside site or modified.
If you cancel the import, run IMPORT-FNAC3.cmd later and refresh.
You can also drag the original EXE onto IMPORT-FNAC3.cmd.
Mac/Linux: run sh start.sh.

AUDIO
22,050 Hz is the highest internal audio sample rate supported by this
BoxedWine build. Automatic uses AudioWorklet where supported.
Try SDL if the sound is broken, or 11,025 Hz for lower CPU use.
Higher browser output sample rates do not restore missing source detail.

SAVES
Storage is local IndexedDB with per-game archives. Keep the same browser,
host and port. Do not clear site data. Cross-device/cloud saves and full
in-game save behavior were not verified. Do not treat this as a backup.

NITROARCADE
This is a private localhost compatibility test, not a production release.
Only redistribute either original game with permission.
After importing, the www folder is a self-contained static web root.
MT modes need COOP/COEP response headers, already enabled on localhost.
An embedded iframe may require cross-origin isolation on the parent as well.
The launcher does not patch your existing NitroArcade catalog.

ENGINE / LICENSING
BoxedWine 26.1.1 (26R2 build 28) and TinyCore Wine 11.0 filesystem rev 67.
https://github.com/danoon2/Boxedwine/tree/f64bb0bcf24df3cba50a2fce06ee60f9c9631622
https://github.com/danoon2/Boxedwine/releases/tag/26.1.1
GPL v2 or later for BoxedWine; original notices in www/licenses.
Wine and bundled libraries retain their licenses. Wine source:
https://gitlab.winehq.org/wine/wine
The NitroEXE launcher and browser UI are original integration files.
The four upstream engine builds are unmodified except UI HTML links.
