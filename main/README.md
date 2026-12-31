# Odoo 17 development setup

## Folders

- `odoo/` – Odoo 17 source code (don't edit)
- `custom-addons/` – **your modules go here** (e.g. the tutorial's `app_one` module)
- `venv/` – Python 3.11 environment with Odoo's libraries
- `pgsql/` – PostgreSQL 17 program files
- `pgdata/` – the database files (don't edit)
- `odoo.conf` – Odoo settings (database `odoo17`, port 8069)

## Daily use (in PowerShell)

Start Odoo (also starts the database):

    C:\Users\User\odoo\main\start-odoo.ps1

Then open http://localhost:8069 and sign in with `admin` / `admin`.
Stop Odoo with Ctrl+C. To stop the database too:

    C:\Users\User\odoo\main\stop-db.ps1

## VS Code

Open `C:\Users\User\odoo\main` in VS Code. Press **F5** (or Run and Debug → "Odoo 17") to start the
database and Odoo with the debugger attached — click left of a line number in your module
to set a breakpoint. Use "Odoo 17 (upgrade app_one module)" after changing your module's
Python files or adding fields. Don't run `start-odoo.ps1` at the same time (both use port 8069).

## While doing the tutorial

After you change Python files in your module, restart Odoo and upgrade the module:

    C:\Users\User\odoo\main\start-odoo.ps1 -u app_one

Restart and upgrade `app_one` every time you save a file in `custom-addons` (then refresh the browser with F5):

    C:\Users\User\odoo\main\dev-odoo.ps1

Or in VS Code: Terminal → Run Task → "Odoo: restart on save". Press Ctrl+C to stop it.

Turn on Developer Mode in Odoo: Settings → scroll down → Activate the developer mode.
