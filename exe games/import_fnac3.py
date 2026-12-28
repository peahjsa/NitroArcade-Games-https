from pathlib import Path
import hashlib
import os
import sys
import zipfile

DATA = Path(__file__).resolve().parent / "www" / "data"
EXPECTED_SHA256 = "549a95d0d11bf0f2af0de47e6842af75afdcb60f964213e2eab2fba2cc160731"

def file_hash(path):
    with path.open("rb") as file:
        digest = hashlib.sha256()
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def import_game(path):
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise ValueError("File not found.")
    print("Checking your original FNAC 3 executable...", flush=True)
    if file_hash(path) != EXPECTED_SHA256:
        raise ValueError("This is not the same FNAC 3 EXE supplied for testing. Choose that original file.")
    DATA.mkdir(parents=True, exist_ok=True)
    target = DATA / "fnac3.zip"
    temporary = DATA / "fnac3.zip.part"
    try:
        print("Preparing the game archive. This can take a minute...", flush=True)
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
            archive.write(path, arcname="fnac3.exe")
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)
    print("FNAC 3 imported successfully.", flush=True)

def choose_file():
    try:
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        try:
            return filedialog.askopenfilename(title="Choose your original Five Nights at Candy's 3.exe", filetypes=[("Windows executable","*.exe"),("All files","*.*")])
        finally:
            root.destroy()
    except Exception:
        return input("Enter the full path to your FNAC 3 EXE (or Enter to skip): ").strip().strip('"')

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else choose_file()
    if not path:
        print("Import skipped.")
        return 1
    try:
        import_game(path)
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        print(f"Import failed: {exc}")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
