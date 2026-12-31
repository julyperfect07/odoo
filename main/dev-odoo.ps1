# Starts the database (if needed), then runs Odoo and restarts it with -u app_one
# every time you save a file in custom-addons. Refresh the browser (F5) after a restart.
# Press Ctrl+C to stop.

& "$PSScriptRoot\start-db.ps1"
& "$PSScriptRoot\venv\Scripts\python.exe" "$PSScriptRoot\dev-watch.py"
