"""Run Odoo and restart it, upgrading every module in custom-addons, each time a file there is saved.

Start it with:  .\\dev-odoo.ps1
Stop it with:   Ctrl+C
After each restart, refresh the browser (F5).
"""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent / "main"  # Odoo and Python are shared with the old project
ADDONS = ROOT / "custom-addons"
WATCHED = {".py", ".xml", ".csv", ".css", ".scss", ".js"}


def custom_modules():
    # Every folder in custom-addons with a __manifest__.py. Odoo only upgrades
    # the installed ones; a new module must be installed once from Apps first.
    return sorted(p.parent.name for p in ADDONS.glob("*/__manifest__.py"))


def odoo_cmd():
    cmd = [
        str(MAIN / "venv" / "Scripts" / "python.exe"),
        str(MAIN / "odoo" / "odoo-bin"),
        "-c",
        str(ROOT / "odoo.conf"),
        "--dev=xml",
    ]
    modules = custom_modules()
    if modules:
        # Upgrade every module and run its tests (tests/ folder); results appear in the log
        cmd += ["-u", ",".join(modules), "--test-tags", ",".join(f"/{m}" for m in modules)]
    return cmd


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
    cmd = odoo_cmd()
    print(f"\n[dev-watch] Starting Odoo and upgrading {', '.join(custom_modules()) or 'nothing yet'} ...", flush=True)
    return subprocess.Popen(cmd, cwd=ROOT)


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
