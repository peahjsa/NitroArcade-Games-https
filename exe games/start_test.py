from pathlib import Path
import sys
from import_fnac3 import import_game, choose_file, DATA
from serve import main as serve

if __name__ == "__main__":
    if not (DATA / "fnac3.zip").is_file():
        print("First launch: select your original FNAC 3 EXE, or cancel to test only Chipper.")
        file = choose_file()
        if file:
            try:
                import_game(file)
            except (ValueError, OSError) as exc:
                print(f"FNAC 3 import failed: {exc}\nYou can retry with IMPORT-FNAC3.cmd.")
    serve()
