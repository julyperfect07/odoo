# Starts the database (if needed), then runs the revision project and restarts it
# every time you save a file in custom-addons. Refresh the browser (F5) after a restart.
# Uses the Odoo code, Python and PostgreSQL from ..\main. Press Ctrl+C to stop.

$main = Join-Path (Split-Path $PSScriptRoot -Parent) "main"
& "$main\start-db.ps1"
& "$main\venv\Scripts\python.exe" "$PSScriptRoot\dev-watch.py"
