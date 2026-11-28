"""Run Odoo and restart it with `-u app_one` every time a file in custom-addons is saved.

Start it with:  .\\dev-odoo.ps1
Stop it with:   Ctrl+C
After each restart, refresh the browser (F5).
"""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ADDONS = ROOT / "custom-addons"
MODULE = "app_one"
WATCHED = {".py", ".xml", ".csv", ".css", ".scss", ".js"}

ODOO_CMD = [
    str(ROOT / "venv" / "Scripts" / "python.exe"),
    str(ROOT / "odoo" / "odoo-bin"),
    "-c",
    str(ROOT / "odoo.conf"),
    "-u",
    MODULE,
    "--dev=xml",
]


def snapshot():
    files = {}
    for path in ADDONS.rglob("*"):
        if path.suffix in WATCHED and "__pycache__" not in path.parts:
            try:
                files[path] = path.stat().st_mtime
            except OSError:
                pass
    return files


def start():
    print(f"\n[dev-watch] Starting Odoo and upgrading {MODULE} ...", flush=True)
    return subprocess.Popen(ODOO_CMD, cwd=ROOT)


def stop(proc):
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def main():
    before = snapshot()
    proc = start()
    print("[dev-watch] Watching custom-addons. Save a file to restart. Ctrl+C to stop.", flush=True)
    try:
        while True:
            time.sleep(1)
            now = snapshot()
            if now == before:
                continue
            # Wait until saving has finished (editors and formatters can write twice)
            time.sleep(0.5)
            now = snapshot()
            changed = sorted(
                str(p.relative_to(ROOT)) for p in set(now) | set(before) if now.get(p) != before.get(p)
            )
            before = now
            print(f"\n[dev-watch] Changed: {', '.join(changed)}", flush=True)
            stop(proc)
            proc = start()
    except KeyboardInterrupt:
        print("\n[dev-watch] Stopping Odoo ...", flush=True)
        stop(proc)
        sys.exit(0)


if __name__ == "__main__":
    main()
