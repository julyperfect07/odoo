# Odoo 17 Course Log

An ordered record of what I learned in each lesson while building the `app_one` module (a Real Estate app).
Used later to:

1. build a mind-map summary for studying
2. generate practice tasks in a new project

Claude keeps this file up to date: add a new lesson entry at the end after each lesson/commit.

---

## Lesson 1: Project setup (`eda829e` First commit, 2026-10-26)

- Workspace layout:
  - `odoo/`: Odoo 17 source
  - `custom-addons/`: my modules
  - `venv/`, `pgsql/`, `pgdata/`: Python environment and the database
- `odoo.conf`: `addons_path`, `db_name = odoo17`, `db_user = odoo`, port 8069
- A module needs two files at minimum:
  - `__init__.py`: imports the `models` package
  - `__manifest__.py`: `name`, `author`, `version` (`17.0.x.y.z`), `depends: ['base']`, `data: []`, `application: True`
- Start the app with `start-odoo.ps1`

## Lesson 2: Model types and log access (`a375f04`, 2026-10-31)

- `models.Model`: a normal model, stored in a database table
- `models.TransientModel`: temporary records that get cleaned up automatically (used for wizards)
- `models.AbstractModel`: no table; a base other models inherit from (mixin)
- `_name`: the technical name of the model (`model.a`), which becomes the table name (`model_a`)
- `_log_access = False`: turns off the automatic `create_uid`, `create_date`, `write_uid` and `write_date` fields
  - This lesson's code wrote `_log_access : False`. That's a type hint, not an assignment, so the setting does nothing.
- (These example models were deleted later, in Lesson 6.)

## Lesson 3: The property model (`8826d57`, 2026-10-31)

- `models/__init__.py` has to import every model file
- Basic field types:
  - text: `Char`, `Text`
  - date: `Date`
  - numbers: `Float`, `Integer`
  - true/false: `Boolean`
  - fixed list of choices: `Selection`
- Field options: `required`, `default`, `size`, `digits=(precision, scale)`

## Lesson 4: Views, menus, security ("Sheet record", `1e270ae`, 2026-10-31)

- Manifest `data` list: each XML or CSV file is loaded in the order listed
- Security, `security/ir.model.access.csv`:
  - columns: `id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink`
  - `model_id:id` is `model_` + the model's name with dots replaced by `_`
  - Without this file, the model is invisible to users
- Menus:
  - `<menuitem>` uses `id`, `name`, `parent`, `action`
  - The root menu has no parent and appears as the app on the home screen
- Views are `<record model="ir.ui.view">` with `name`, `model` and `arch type="xml"`
  - Tree (list) view: `<tree>`
  - Form view: `<form><sheet>` with `<div class="oe_title">`, `<label for>`, `<h1>` and nested `<group string="">`
- Action: `<record model="ir.actions.act_window">` with `res_model`; the menu item links to it

## Lesson 5: CRUD operations and the search view (`029f2a0`, 2026-11-02)

- Overriding the ORM methods, always calling `super()`:
  - create: `@api.model_create_multi def create(self, vals)`
  - read: `_search(self, domain, offset, limit, order, ...)`
  - update: `write(self, vals)`
  - delete: `unlink(self)`
- Search view `<search>`:
  - `<field>`: what the search box can search by
  - `<filter domain="[('garden','=',True)]">`: a predefined filter
  - `<filter context="{'group_by': 'garden'}">`: a "group by" option
- Domains are written as `[('field', 'operator', value)]`
- View attribute `required="1"` makes a field required in this view only

## Lesson 6: One2many and Many2one relations (`8a4547b`, 2026-11-02)

- New model `owner` (fields `name`, `phone`, `address`) with its own view file, menu entry and access row
- `Many2one`: on `property`, `owner_id = fields.Many2one('owner')`
  - Many properties point to one owner
  - Stored as a database column
- `One2many`: on `owner`, `property_ids = fields.One2many('property', 'owner_id')` (my code spells it `propery_ids`)
  - It's the reverse side: it needs the matching Many2one field's name
  - It is not stored as a column
- A "Configuration" submenu was added to group setup screens

## Lesson 7: Many2many (`622ed4f` "1 to many, many 2 many", 2026-11-12)

- New model `tag`, with view, menu and access row
- `Many2many`: `tag_ids = fields.Many2many('tag')`
  - Odoo creates a relation table automatically
- Widget `many2many_tags` shows the tags as chips in the form view

## Lesson 8: App icon (`cb1d8e5` "add icon", 2026-11-12)

- The root menu takes `web_icon="app_one,static/description/<file>.svg"`
- The icon file lives in the module's `static/description/` folder

## Lesson 9: Selection field and statusbar (`c4eeaeb` "Selection", 2026-11-12)

- `state = fields.Selection([('draft','Draft'), ('pending','Pending'), ('sold','Sold')], default='draft')`
- Form view `<header>` with `<field name="state" widget="statusbar"/>`
  - `options="{'clickable': 1}"` lets users click a stage to change it (I removed this in Lesson 10)

## Lesson 10: Header buttons, computed fields, depends vs onchange (`f1415eb`, 2026-11-19)

- Buttons in the `<header>`: `<button name="action_draft" type="object" class="btn-primary" string="..."/>`
  - `type="object"` calls the Python method with that `name`
  - `invisible="state == 'draft'"` is the Odoo 17 way to hide something with a condition (the old `attrs` is gone)
- Action methods loop over records: `for rec in self: rec.state = 'sold'`
- Constraints:
  - `@api.constrains('bedrooms')`: check the value and raise `ValidationError`
  - `_sql_constraints = [('unique_name', 'unique(name)', 'message')]`
- Computed field: `diff = fields.Float(compute='_compute_diff', store=1, readonly=0)`
  - `@api.depends('expected_price', 'selling_price', 'owner_id.phone')`
    - These are the fields that trigger a recompute
    - A dotted path like `owner_id.phone` follows a relation
  - `store=True`: the value is saved in the database, so you can search and group by it
  - `readonly=False`: the user can edit the computed value
- `@api.onchange('expected_price')` compared with `@api.depends`:
  - `depends` (computed fields):
    - Runs whenever a listed field changes, whether from the form, the code or a related record (`owner_id.phone`)
    - Works on real saved records
  - `onchange`:
    - Runs only while the user edits that field in the form (local fields of the view)
    - Works on a temporary "pseudo-record" that isn't saved yet
    - Can return `{'warning': {'title': ..., 'message': ..., 'type': 'notification'}}` to show a pop-up
- Controlling the state flow with buttons instead of letting the user click the statusbar (`clickable` removed)

## Lesson 11: Custom CSS with assets (`988f5ee`, 2026-11-19)

- Put CSS files in `static/src/css/` inside the module
- Register them in the manifest with an `assets` bundle:
  - `"assets": {"web.assets_backend": ["app_one/static/src/css/property.css"]}`
  - `web.assets_backend` is the bundle used by the backend (the normal Odoo UI)
  - Write paths with forward slashes, starting with the module name
- Give a view a CSS class, e.g. `<tree class="header_custom">`, and target it from the CSS
  - `.header_custom table thead > tr > th { ... }` styles the list's header cells
  - `th:nth-child(2)` targets one specific column, e.g. to set its width
  - Odoo's own styles are strong, so `!important` is often needed to override them
- Changing the manifest (adding `assets`) needs `-u app_one`
- After CSS changes, hard-refresh the browser (Ctrl+Shift+R), or open the UI with `?debug=assets` in the URL so assets are not minified or cached (slower, so only use it while working on CSS). Note: `--dev=assets` is not an Odoo 17 option and does nothing

## Lesson 12: Model inheritance and view inheritance (`f2c0dc3`, 2026-11-19)

- Depending on other apps: `"depends": ["base", "sale_management", "account"]`
  - Odoo 17 Community has no `account_accountant` (that module is Enterprise only)
- Model inheritance (Odoo's own kind; a model class always extends `models.Model` in Python, but that part isn't the inheritance being taught here):
  - **Extension**: `_inherit = "sale.order"` with no `_name`
    - Adds fields and methods to the existing model and its table
    - `property_id = fields.Many2one("property")` adds a `property_id` column (integer + foreign key) to `sale_order`
  - **Classical (prototype)**: `_name = "client"` + `_inherit = "owner"`
    - Creates a new model with its own table that copies the parent's fields and methods
  - **Delegation**: `_inherits = {"sale.order": "order_id"}` links to a parent record and shows its fields
- Overriding a method and calling the original with `super()`:
  - `def action_confirm(self): res = super().action_confirm(); ...; return res`
  - Always return what `super()` returned
  - `print()` output goes to the server terminal, not the browser
- Import every new model file in `models/__init__.py`, or Odoo never loads it
- View inheritance: an `ir.ui.view` record with `inherit_id` pointing at the parent view
  - `<field name="inherit_id" ref="sale.view_order_form" />` (`module.xml_id`)
  - Inside `arch`, find an element and set `position`: `<field name="partner_id" position="after">`
  - `position` can be `after`, `before`, `inside`, `replace` or `attributes`
- A new XML file in `data` (or a new field) needs `-u app_one`; `--dev=xml` alone doesn't load it

## Lesson 13: Related fields (`f41b2f3`, 2026-11-28)

- A related field shows a field of a linked record directly on this model:
  - `owner_phone = fields.Char(related="owner_id.phone")`
  - `owner_address = fields.Char(related="owner_id.address")`
  - The path starts with a Many2one on this model (`owner_id`), then the field on the other model (`phone`)
  - The field type must match the target field (`phone` is a `Char`, so `owner_phone` is a `Char`)
- Pick the owner in the form and the phone and address fill in at once, before you save
- By default a related field:
  - is **not stored** (`store=False`): no column of its own, and the value is read from the owner each time
    - Turning a plain field into a related field leaves its old column in the database. Odoo never drops columns; it just stops using them.
  - is **read-only**
- With `readonly=False` (my code writes `readonly=0`), editing the phone on the property **writes it back to the owner record**, so every property of that owner changes too
- Add `store=True` if you need to search, group or sort by it
- Changing a field to a related field is a Python change, so restart with `-u app_one`

## Lesson 14: SQL constraint on the owner (`64fb0d6`, 2026-11-28)

- `_sql_constraints = [("unique_name", "unique(name)", "This name exists")]` on `owner`
  - Each tuple is (constraint name, SQL constraint, error message shown to the user)
  - PostgreSQL enforces it, and Odoo names it `<table>_<name>`: `owner_unique_name`
  - It's added to the database during `-u app_one`
- If records that break it already exist, Odoo can't add it:
  - The log says `Table 'owner': unable to add constraint 'owner_unique_name' as unique(name)`, as a warning
  - The module still loads, but nothing is checked
  - Fix: remove or rename the duplicates, then run `-u app_one` again
- Compared with `@api.constrains` (Lesson 10):
  - `_sql_constraints` is checked by the database; a Python constraint is checked by Odoo
  - A Python constraint only runs on create and write, and never checks the records that already exist

## Lesson 15: Chatter and field tracking (`3e2c893`, 2026-11-28)

- Add `"mail"` to `depends` in the manifest
- Inherit two mixins on the model: `_inherit = ["mail.thread", "mail.activity.mixin"]`
  - `_name = "property"` stays, so this extends my own model with the mixins' fields and methods (Odoo allows several parents in a list)
  - `mail.thread`: messages, followers, tracking
  - `mail.activity.mixin`: scheduled activities (to-dos, calls, meetings)
  - Ruff warns `RUF012` about the list; Odoo only reads it once at startup, so silence it with `# noqa: RUF012`
- Chatter in the form view, after `</sheet>` and inside `<form>`:
  - `<div class="oe_chatter">` with `<field name="message_follower_ids"/>`, `<field name="activity_ids"/>`, `<field name="message_ids"/>`
  - Those fields come from the mixins, not from my model
- `tracking=True` on a field (`description`, `date_availability`; my code writes `tracking=1`) logs every change in the chatter, e.g. `Date Availability: old → new`
  - Logged only when the record is saved
- `_description = "Property Record"` gives the model a readable name, which the chatter uses in its messages
- New mixins and `tracking` are Python changes, so restart with `-u app_one`

## Lesson 16: Notebook with an editable One2many of lines (`f7101fe`, 2026-11-28)

- New model `property.line` (fields `property_id`, `area`, `description`), written in `property.py`
  - It's a separate top-level class. I first indented it inside `class property` by mistake; a model class must start at the left margin.
  - Since it's in `property.py`, `models/__init__.py` needs no change
  - Access row: `access_property_line,...,model_property_line,,1,1,1,1`
- On `property`: `line_ids = fields.One2many("property.line", "property_id")`
  - Each line points back to its property through the Many2one `property_id`
- Form view tabs: `<notebook>` with `<page string="Bedrooms">` inside the `<sheet>`
- Show the One2many as an inline list: put a `<tree editable="bottom">` inside `<field name="line_ids">`
  - The tree lists the line model's columns (`description`, `area`)
  - `editable="bottom"` adds and edits rows right in the list, with no pop-up (`"top"` adds new rows at the top)
- New model + new field means restart with `-u app_one`; otherwise the browser shows `"property"."line_ids" field is undefined`

## Lesson 17: Extending contacts (`res.partner`): computed vs related price (`bd1f3b5`, 2026-11-28)

- Add `"contacts"` to `depends`; the new `models/res_partner.py` is imported in `models/__init__.py`; `views/res_partner_view.xml` is added to `data`
- Extend the contact model: `_inherit = "res.partner"` (no `_name`), with `property_id = fields.Many2one("property")` and `price`
- View inheritance on `base.view_partner_form`: `<field name="vat" position="after">` puts `property_id` and `price` under Tax ID
  - Mistakes I made: a line break inside `ref="..."` (Odoo then looks for a module called "⏎base"), and `<fields>` instead of `<field>` (Odoo silently skips unknown tags, so nothing shows and there's no error)
- Two ways to show the property's selling price on the contact:
  1. Computed + stored: `price = fields.Float(compute="_compute_price", store=1)` with `@api.depends(...)`
     - Without `@api.depends`, a stored compute is never recomputed, so price stayed 0
     - `@api.depends("property_id")` (my version) recomputes when the property changes, but not when its selling price changes; `@api.depends("property_id.selling_price")` covers both
     - If a stored column already exists, an upgrade doesn't recompute old records
  2. Related: `price = fields.Float(related="property_id.selling_price")` (the version I kept)
     - Shorter, always up to date, read-only, not stored (see Lesson 13)
- In `__manifest__.py`, Ruff warns `B018` (useless expression) about the bare dict. Odoo reads the file with `ast.literal_eval`, so it must stay a bare dict; silence the warning with `# noqa: B018`

## Lesson 18: Practice task 1, a To-Do app built from scratch (`todo_app` module, `2d13c27`, 2026-12-02)

A new module built on my own from the instructor's task, using everything from Lessons 1–17.

- Module skeleton: `__init__.py`, `__manifest__.py` (`depends: ["base", "contacts"]`, `application: True`), `models/`, `security/`, `views/`
  - `data` must be a **list** `[...]`, not a set `{...}`: a set has no order, and Odoo loads the files in order (security, then menus, then views)
- Model `todo.task`: `name` (Char, required), `assign_to_id` (Many2one `res.partner`), `description` (Text), `due_date` (Date), `status` (Selection new / in_progress / completed, default `new`)
  - Field types start with a capital letter: `fields.Date()`. Lowercase `fields.date` is Python's plain `date` class, not an Odoo field.
  - Selection options are tuples: `[("new", "New"), ...]`, not one flat list
  - Buttons `action_new`, `action_in_progress` and `action_completed` set the status (Lesson 10)
- Extra: link Assign To back to the contact by inheritance
  - `_inherit = "res.partner"` with `task_ids = fields.One2many("todo.task", "assign_to_id")`
  - Contact form: `inherit_id` `base.view_partner_form` + `<page name="internal_notes" position="after">` adds a "Tasks" tab
- Security row: `access_todo_task,access_todo_task,model_todo_task,,1,1,1,1`
  - The empty `group_id:id` column still needs its comma. Without it, every value shifts left: `No matching record found for external id '1' in field 'Group'`
- Menus: a root `To-Do` menu (no parent) in `base_menu.xml`, and `All Tasks` with an action in `todo_task_view.xml`. The action must come before the menuitem that uses it.
- Installing my own module for the first time: Developer Mode, then Apps → Update Apps List, remove the "Apps" filter, search, Activate. A failed install is rolled back completely.
- Views: tree, form (`<header>` with buttons + statusbar **above** `<sheet>`), and search:
  - `<field>` = search by a real field; `<filter>` = a predefined option (its `name` is just a unique label)
  - Status filters use `domain`, group-bys use `context="{'group_by': 'field'}"`, and `<separator/>` goes between them
- Mistakes I made, and what Odoo said:
  - `<field model="model">` instead of `name="model"`, an empty `<record />`, and `<record name=...>` instead of `id=`: "does not fit the required schema"
  - The form view reused the tree view's `id`, so it overwrote it: "The root node of a tree view should be a `<tree>`, not a `<form>`"
  - `<seperator/>`: "Did not expect element seperator there" (search views are checked strictly)
  - `<field name="group_status">` instead of `<filter>`, and a `context` missing its `}`
  - Typos in names: `assgin_to_id`, `assign_to` instead of `assign_to_id`
  - A new XML file not listed in the manifest's `data` is never loaded, and there's no error
  - One broken XML file stops the whole server ("Internal Server Error" on every page), not just that app

## Lesson 19: Building model, `_rec_name`, and the reserved `name` and `active` fields (`8e72fbe`, 2026-12-07)

- New model `building` (`number`, `code`, `description`) with chatter (`mail.thread` + `mail.activity.mixin`), plus its own views, action and menu (under Properties), and an access row
- `_rec_name`: chooses which field is a record's display name, shown in Many2one dropdowns, breadcrumbs and the form title
  - e.g. `_rec_name = "code"`
  - Without `_rec_name`, Odoo uses the field called `name` if the model has one; otherwise records show as `building,1`
  - So adding `name = fields.Char()` does the same job as `_rec_name = "name"`
- Reserved field names Odoo treats specially:
  - `name`: the default display name (see above)
  - `active = fields.Boolean(default=True)`: turns on archiving
    - Records with `active = False` are hidden from lists and searches
    - The form gets **Archive** / **Unarchive** in the ⚙ Action menu
    - Added to both `property` and `building`
- See archived records with a search filter on `active`: `<filter name="archived" string="Archived" domain="[('active', '=', False)]"/>`
  - Mistake I made: `<field name="archive"/>`. There's no field called `archive` (that's only the action's name), so Odoo stopped with `Field "archive" does not exist in model "property"`
- More mistakes in this lesson: `models.Modal` (should be `Model`); `__name` (two underscores, so Python renames it and Odoo never sees it; should be `_name`); the model misspelled as `bulding` in the views; a menu `parent` that didn't exist; `<seperator/>` again

## Lesson 20: Server action "Closed" in the Action menu (`a8c772d`, 2026-12-07)

- New state `("closed", "Closed")` in the property `state` Selection, and a method `action_closed()` that sets it
- A server action is a `<record model="ir.actions.server">` that runs Python from the UI:
  - `name`: the label in the menu ("Closed")
  - `model_id` `ref="model_property"`: the model it runs on
  - `binding_model_id` `ref="model_property"`: adds it to that model's **⚙ Actions** menu (list and form). Without it, the action exists but has no button.
  - `state` = `code`: this action runs Python code
  - `code`: `action = records.action_closed()`. `records` holds the selected records; assigning to `action` lets the method return an action for the UI to run
- Use it: select records in the list, then **⚙ Actions → Closed**, which changes them all at once (unlike a header button, which works on one record)
- Mistake I made: `<record>` without `model="ir.actions.server"`. Odoo then reports "does not fit the required schema … extra content: record, line 2". Line 2 is just the first record in the file; the broken record can be anywhere.

## Lesson 21: Scheduled action (cron) to flag late properties (`04b0f00`, 2026-12-07)

- New fields on `property`: `expected_selling_date` (Date, tracked) and `is_late` (Boolean)
- Method run by the cron:
  - `def check_expected_selling_date(self)`: `self.search([])` gets all properties, and each one whose date has passed gets `is_late = True`
  - From a cron, `self` is the empty model, not records, so the method searches for the records itself instead of looping over `self`
  - Today's date: `fields.Date.today()` is the Odoo way. `fields.date.today()` also works, because `fields.date` is Python's plain `date` class.
  - (My version never sets `is_late` back to `False` when the date moves into the future)
- A scheduled action is a `<record model="ir.cron">`:
  - `model_id`, `state` = `code`, and `code` = `model.check_expected_selling_date()`
    - Inside the code the variables are `env`, `model`, `record` and `records`. `models.` would fail with a `NameError`, but only when the cron runs, not at upgrade.
  - `interval_number` = `1`, `interval_type` = `days`: runs once a day
  - `numbercall` = `-1`: run forever. In Odoo 17 it's `numbercall`, not `numbercalls`.
  - `active` is already `True` by default
  - Test it without waiting: Developer Mode → Settings → Technical → Scheduled Actions → open it → **Run Manually**
- Red rows in the list: `<tree decoration-danger="is_late">`. The field must be in the view, so I added it with `<field name="is_late" invisible="1"/>`.
  - Other decorations: `decoration-success` (green), `decoration-warning` (orange), `decoration-info` (blue), `decoration-muted` (grey)
- Mistake I made: writing comments as `# text` in XML. In XML that's plain text, not a comment, and Odoo rejects the file with "does not fit the required schema". XML comments are `<!-- text -->`.

## Lesson 22: QWeb report for properties (`a37035f`, 2026-12-07)

- New folder `reports/` with `property_report.xml`, added to the manifest's `data` (security was also moved to the top of `data`)
- The report action is a `<record model="ir.actions.report">`:
  - `name`: the label in the 🖨 **Print** menu
  - `model`: the model's technical name as **text**, `<field name="model">property</field>`, not a `ref` (unlike `model_id` / `binding_model_id`)
  - `report_type`: `qweb-html` (shown in the browser) or `qweb-pdf` (needs wkhtmltopdf)
  - `binding_model_id` + `binding_type` = `report`: puts it in that model's Print menu
  - `report_name`: `module.template_id`, the template that draws the report
- The template is a `<template id="property_report_template">`:
  - `t-call="web.html_container"`, then `t-call="web.external_layout"` adds the company header and footer
  - `t-foreach="docs" t-as="o"`: `docs` holds the selected records, and `o` is one of them
  - Showing values:
    - `t-esc="o.postcode"` prints a plain value
    - `t-field="o.owner_id"` prints it formatted the way Odoo shows that field type (e.g. a Many2one shows its name)
  - Nested loop over a One2many: `t-foreach="o.line_ids" t-as="line"`
  - A `<style>` tag inside the template, with my own classes (`pr-title`, `pr-table`) so it doesn't touch Odoo's header and footer
- Mistakes I made:
  - `ir.action.report` instead of `ir.actions.report` (every action model is plural: `ir.actions.act_window`, `ir.actions.server`, `ir.actions.report`), which crashed with `KeyError: 'ir.action.report'`
  - `ref="model_property"` on the `model` field
  - `o.post_code` instead of `o.postcode`, which gave `'property' object has no attribute 'post_code'` when printing
  - `t-asc` instead of `t-esc`
  - `<td>` directly inside `<tbody>` without a `<tr>` (the browser fixes this by itself)

## Lesson 23: Practice task 2, To-Do phase two: lines, archiving, server action, cron, report (`8a73478`, 2026-12-08)

Lessons 16 and 19–22 applied again on my own, this time to `todo_app`.

- **Timesheet lines.** A new model `todo.line` (`task_id` Many2one, `description`, `date`, `time`) shown as `line_ids` (One2many) on the task.
  - The One2many's second argument must be the exact name of the line's Many2one: `fields.One2many("todo.line", "task_id")`
  - Form: a `<notebook>` with a `<page>` after the `<group>`, inside `<sheet>`, holding `<field name="line_ids">` with `<tree editable="bottom">`. Its columns are the **line's** fields.
  - The new model needs its own security row: `access_todo_line,...,model_todo_line,,1,1,1,1`
- **Constraint: total time can't be bigger than the estimate.**
  - `@api.constrains("estimated_time", "line_ids")` lists **both** fields, so changing either side triggers it
  - Use `raise ValidationError(...)`, not `return`
- **Computed `total_time`.**
  - `fields.Float(compute="_compute_total_time")` with `@api.depends("line_ids.time")`
  - A dotted path reaches through the relation into each line's field (like `"owner_id.phone"` in Lesson 13)
- **Archiving.** Add `active = fields.Boolean(default=True)`. Archive/Unarchive then appears in the Action menu.
  - The **list** shows Archive if the *model* has `active`. The **form** shows it only if `active` is *in the form view*. That's Odoo's own rule in `form_controller.js`.
  - Archived filter: `domain="[('active', '=', False)]"`
- **Search filter groups.** Filters in the same group combine with **OR**, and a `<separator/>` starts a new group, which combines with **AND**. So Archived needs its own group: New + Archived then means "archived tasks that are New".
- **Server action "Closed".**
  - Add `("closed", "Closed")` to `status`, plus an `action_closed` method
  - Then a `<record model="ir.actions.server">` with `model_id` + `binding_model_id` `ref="model_todo_task"`, `state` = `code`, and `action = records.action_closed()`
- **Cron that flags late tasks.**
  - `is_late` Boolean, plus a `check_due_date` method that uses `self.search([])`, because the cron calls it on the model and not on records
  - `ir.cron` record with `model.check_due_date()`
  - Red rows: `<tree decoration-danger="(is_late)">`, and `is_late` must be **in** the tree (`invisible="1"`), or Odoo says "must be present in view but is missing"
  - Test it without waiting a day: Settings → Technical → Scheduled Actions → Run Manually
- **Task report**, a PDF following the instructor's design:
  - `report_type` = `qweb-pdf`. Page numbers only exist in PDFs.
  - `model` is the Python name as text (`todo.task`), but `ref` is the XML ID (`model_todo_task`)
  - Loop `docs` **outside** `web.external_layout`, so every task gets its own page with the company header and footer (logo, address, email, page numbers come from the company settings, not from my code)
  - `t-field` formats dates and shows the partner's name; `t-esc` prints raw values
  - Row number: `t-foreach="o.line_ids" t-as="line"` gives `line_index`, which starts at 0, so print `line_index + 1`
  - `colspan="4"` stretches one cell across 4 columns, for the "Timesheet" title row and the "Total Time" label
- Mistakes I made, and what Odoo said:
  - `ir.action.server` (needs the **s**): `KeyError: 'ir.action.server'`
  - `ref="model_todo.task"`: an XML ID has no dot
  - `numbercalls`: "Invalid field 'numbercalls' on model 'ir.cron'"
  - `<record name=...>` again: "Element odoo has extra content: record"
  - In the report, `o.date` and `o.time` on the **task**: those fields live on each line, so loop over `o.line_ids`

## Lesson 24: The environment object `self.env` (`aac7a15`, 2026-12-09)

An `action` button on the property form prints what `self.env` gives you. The output shows up in the server log or terminal, not in the browser.

- `self.env.company`: the current company, e.g. `.name` and `.id`
- `self.env.uid` and `self.env.user`: the logged-in user. `self.env.user` is a full record (`.id`, `.name`, `.email`, ...)
- `self.env.context`: a dict of extra info sent with the request, such as language, timezone and the active company
- `self.env.cr`: the database cursor, used for raw SQL
- `self.env["model.name"]`: reach **any** model from any method, then `.create({...})`, `.search([])` and so on
  - e.g. `self.env["owner"].create({"name": "name1", "phone": "1111"})` creates an owner from the property model
- In debug mode, hovering over a field shows its technical name. That's the name to use after the dot.
- Mistake to watch: `self.env.user.mail`. There's no `mail` field on users; the field is `email`.
- Done on purpose: clicking the button a second time fails, because creating `"name1"` again breaks the `unique(name)` SQL constraint from Lesson 14. That shows the constraint also applies to records made from code.

## Lesson 25: Sequence for the property reference (`59398be`, 2026-12-09)

Each new property gets an automatic reference like `PRT00001`.

- Field: `ref = fields.Char(default="New", readonly=1)`. It shows "New" until the record is saved.
- `data/sequence.xml`, listed in the manifest's `data` before the views, holds a `<record model="ir.sequence">` with:
  - `name`: the label in Settings → Technical → Sequences
  - `code`: the key that Python uses to call it (`property_seq`)
  - `prefix`: the text before the number (`PRT`)
  - `padding`: how many digits the number has (`5` gives `00001`)
- Override `create` so the number is taken when the record is saved:
  - `res = super(property, self).create(vals)` does the normal create first, then `res` is the new record
  - `if res.ref == "New": res.ref = self.env["ir.sequence"].next_by_code("property_seq")`
  - `return res`. A `create` override must always return the record.
- Form: `ref` goes in an `<h1>` in the `oe_title` div, with the name under it in an `<h3>`
- Properties that existed before the field was added keep "New". Only new ones get a number.

## Lesson 26: Read-only when closed, and a property history model (`bc35ac2`, 2026-12-09)

- **Lock a closed property.** Put `readonly="state == 'closed'"` on each form field, and on `line_ids` too.
  - The value needs **quotes**: `'closed'`. Without them, Odoo reads `closed` as a field name: "Field 'closed' used in modifier 'readonly' must be present in view but is missing"
  - Hide a button in several states: `invisible="state in ('draft', 'closed')"`
- **New model `property.history`** in `models/property_history.py`:
  - `user_id` is a Many2one to `res.users` (plural, or the log says "unknown comodel_name 'res.user'")
  - `property_id` is a Many2one to `property`; `old_state` and `new_state` are Char
  - Needs: the import in `models/__init__.py`, a security row, and the view file in the manifest
- **Read-only views:** `create="0" edit="0" delete="0"` go on the `<tree>` and `<form>` tags, not on `<sheet>`
- **Writing history from the state buttons:** a helper `create_history_record(old_state, new_state)` calls `self.env["property.history"].create({...})` with `user_id: rec.env.uid`, `property_id: rec.id` and both states
  - Call it **before** `rec.state = "..."`, so `rec.state` is still the old state
- Mistakes I made, and what Odoo said:
  - The model file isn't imported in `__init__.py`: "Model not found: property.history"
  - `fields.Many2one()` with no model name
  - A form whose root tag is `<sheet>` instead of `<form>`
  - `update="0"`, which isn't a view attribute (the right one is `edit="0"`)
  - Reusing the menu id `property_menu_item`, which would overwrite the Properties menu

## Lesson 27: Wizard to reopen a closed property, with a reason (`b167d34`, 2026-12-09)

- **A wizard is a `models.TransientModel`**, a temporary model whose records Odoo cleans up automatically. Here it's `change.state`, with `property_id`, `state` (Draft or Pending) and `reason`.
  - Its own folder: `wizard/` with an `__init__.py`. The root `__init__.py` imports `wizard` next to `models`.
  - It still needs a security row (`model_change_state`), and its view file goes in the manifest as `wizard/...`
- **Wizard view:** a `<form>` with a `<footer>`:
  - Cancel: `special="cancel"` closes the pop-up
  - Confirm: `type="object" name="action_confirm"` calls the wizard's method
  - `property_id` is `invisible="1"`; state and reason are `required="1"`
- **Opening it as a pop-up:**
  - `ir.actions.act_window` with `target` = `new` and `view_mode` = `form`
  - From Python: `action = self.env["ir.actions.actions"]._for_xml_id("app_one.change_state_wizard_action")`, then `action["context"] = {"default_property_id": self.id}`, then `return action`
  - `default_<field>` in the context pre-fills that field in the wizard
  - A server action "Change State" (bound to `property`) runs `action = records.action_open_change_state_wizard()`
- **Confirm:** if the property is closed, set its state to the chosen one, and write history `closed -> new state` with the reason
- **History gets a reason:** a `reason` Char on `property.history` and in its view
  - The helper became `create_history_record(old_state, new_state, reason="")`. The **default** keeps the 4 existing button calls (2 arguments) working.
- Mistakes I made, and what Odoo said:
  - The manifest pointed at `views/...` and then `wizrd/...`, but the file is in `wizard/`: "FileNotFoundError: File not found"
  - Adding a required `reason` argument broke every existing 2-argument call, until it got a default
- Limitation: `self.id` with several properties selected gives "Expected singleton"

## Lesson 28: Copying lines into history (magic tuples), and a computed next time (`388fa5c`, 2026-12-09)

- **History keeps a copy of the bedroom lines.**
  - A new model `property.history.line` (`history_id`, `description`, `area`), linked by `property.history.line_ids`
  - Its own security row. Without one, the browser user gets an access error, both when a state button writes history and when the tab is opened.
  - The history form shows a read-only "Bedrooms" tab
- **Magic tuple `(0, 0, {values})`** creates a new related record inside a `create`/`write`:
  - `"line_ids": [(0, 0, {"description": line.description, "area": line.area}) for line in rec.line_ids]`
  - It's a **snapshot**: later edits to the property's bedrooms don't change old history
- **Time fields:**
  - `create_time = fields.Datetime(default=fields.Datetime.now)`: pass the **function**, with no `()`. With `now()`, the time is taken once when the server starts, and every record gets that same time.
  - `next_time = fields.Datetime(compute="_compute_next_time")` with `@api.depends("create_time")`, then `rec.create_time + timedelta(hours=6)` (`from datetime import timedelta`)
  - Set `False` when there's no create time: a compute must give **every** record a value
  - Without `@api.depends`, the form doesn't recompute live when the source field changes
  - A computed field without `inverse` is always read-only, so `readonly` on it does nothing

## Lesson 29: Security groups, access rights, and hiding menus and fields (`24ea2aa`, 2026-12-10)

- **A group is a `res.groups` record** in `security/security.xml`. Here it's "Property Manager" (`property_manager_group`).
  - `security.xml` goes in the manifest **before** `ir.model.access.csv`, because the CSV refers to the group
- **Access rights (CSV) per group:** the `group_id:id` column is `app_one.property_manager_group`. Leave it empty and the row applies to **everyone**.
  - Rights **add up**: if any row that applies to you allows write, you can write. A global `1,1,1,1` row cancels any read-only group row.
  - **Every row needs its own id.** Two rows with id `access_property` are one record: the second overwrites the first.
- **Hiding by group:**
  - Menu: `groups="app_one.property_manager_group"` on the `menuitem` (**`groups`**, not `group`)
  - Field in Python: `fields.Boolean(groups="...")` hides it everywhere for users outside the group
  - Field in a view: `groups="..."` on the `<field>` hides it in that view only
- Mistakes I made, and what Odoo said:
  - `group=` on a menuitem: "Element odoo has extra content: menuitem" (Internal Server Error)
  - Two CSV rows with the same id: no error, the manager row was silently replaced
- In Odoo 17 a read-only form still looks editable. The access error only shows on save.

## Lesson 30: Record rules, and a groups category (`0d74e5a`, 2026-12-10)

- **Access rights (CSV) control *which models* a group can use. Record rules (`ir.rule`) control *which records*.**
- **Record rule** in `security.xml`:
  - `model_id` with `ref="app_one.model_property"`
  - `domain_force` = `[("create_uid", "=", user.id)]`: each user sees only the properties they created
  - `user` is available inside the domain: it's the logged-in user
  - `perm_read`, `perm_write`, `perm_create`, `perm_unlink` with `eval="True"` choose which operations the rule filters
  - **No `groups` field means a global rule**: it applies to every user, admin included
- **Category:** an `ir.module.category` record ("Real Estate"). Both groups point to it with `category_id`, so they show under one heading on the user form.
  - A second group, "Property User" (`property_user_group`)
- The read-only global `access_property` row was removed. Now only Property Managers have any access to properties.

## Lesson 31: Ribbons on the property form (`970e88a`, 2026-12-13)

- **`<widget name="web_ribbon" .../>`** at the top of the `<sheet>` draws a corner badge
  - `title` is the text, and `bg_color` is a Bootstrap class: `text-bg-danger` (red), `text-bg-success` (green)
  - `invisible` decides when it shows: `invisible="active"` shows "Archived" only when the record is archived, and `invisible="state != 'sold'"` shows "Sold" only when it's sold
- Mistake I made: `bg_colo` instead of `bg_color`. There's no error: Odoo ignores the unknown attribute and uses the default green.

## Lesson 32: Smart button to open the related owner (`650c132`, 2026-12-13)

- **Smart button:** a `<div name="button_box" class="oe_button_box">` at the top of the `<sheet>`, holding a `<button type="object" icon="fa-user" string="Owner">`
  - `invisible="not owner_id"` hides it when the property has no owner
- **The method returns an action dictionary.** It's the `ir.actions.act_window` record from XML, loaded as a Python dict (`type`, `name`, `res_model`, `view_mode`, `views`, `res_id`, `target`, `context`, `domain`). The browser opens whatever it describes.
  - `action = self.env["ir.actions.actions"]._for_xml_id("app_one.owner_action")` loads a copy of the owner action
  - `action["res_id"] = self.owner_id.id` opens that one owner
  - `view_id = self.env.ref("app_one.owner_view_form").id`: `ref` turns an **XML id** into the record, and `.id` gives its database number
  - `action["views"] = [[view_id, "form"]]` replaces "list, then form" with just the form. Without it, the action opens the list first.
  - Finding the view with `ref` alone changes nothing: it only counts once it's put into `action`
- Mistakes I made:
  - `ir.actions.action` instead of `ir.actions.actions`
  - `self.env.ref[...]` instead of `self.env.ref(...)`: it's a method
  - Passing the view record instead of its `.id`

## Lesson 33: Inheriting an existing model and view: a button on invoices (`91aa8bb`, 2026-12-13)

- **Extending a model that already exists:** `_inherit = "account.move"` with **no** `_name`. It adds to the invoice model, it doesn't create a new one.
  - New file `models/account_move.py`, imported in `models/__init__.py`, with a method `action_do_something` (prints a message)
- **Extending an existing view:** a new `ir.ui.view` record with:
  - `model` = `account.move`, and `inherit_id` `ref="account.view_move_form"` (the original invoice form)
  - `<xpath expr="//header" position="inside">` adds the button **inside** the existing header
  - The button: `type="object" name="action_do_something"`
  - The file goes in the manifest (`views/account_move_view.xml`). The module already depends on `account`.
- Mistake I made: `from odoo import field` instead of `fields`: "ImportError: cannot import name 'field' from 'odoo'", and Odoo wouldn't start. Since the file didn't use fields, I removed the import.

## Lesson 34: Unit tests (`5e246cd`, 2026-12-13)

- **Tests live in a `tests/` folder** with its own `__init__.py` (`from . import test_property`). The module's root `__init__.py` does **not** import it: Odoo finds `tests/` by itself.
- **`TransactionCase`** (`from odoo.tests.common import TransactionCase`): each test runs in a transaction that is **rolled back** afterwards, so test records never stay in the database
  - `setUp` runs **before each test**: call `super().setUp()`, then create the test data (`self.property_01_record = self.env["property"].create({...})`)
  - Test methods must be named `test_...` and sit **at class level**. A method indented inside `setUp` is just a nested function, and 0 tests run.
- **`self.assertRecordValues(records, [ {...} ])`**: one dict per record, compared field by field. A mismatch fails and shows the stored value next to the expected one.
  - It converts money, floats and relational fields. A Date field compared to a string like `"2026-12-15"` never matches: use `date(2026, 12, 15)`.
  - Values the code changes on create (like `ref` from the sequence) don't equal what you passed
- **Running tests:** Odoo runs tests only with `--test-enable` or `--test-tags`. `dev-watch.py` now passes `--test-tags /app_one`, so app_one's tests run on every restart and the log says how many ran.
- Test data must pass the model's rules: `name` max 10 characters and unique, `postcode` required, `bedrooms` > 0

## Lesson 35: Controllers: a first API endpoint (`c79a2d6`, 2026-12-13)

- **A controller answers a URL.** It lives in a `controller/` folder with its own `__init__.py` (`from . import test_api`). The module's root `__init__.py` imports `controller`.
- `class TestApi(http.Controller)` with a method decorated by:
  - `@http.route("/api/test", methods=["GET"], type="http", auth="none", csrf=False)`
  - `methods`: which HTTP verbs are accepted
  - `type="http"`: a plain web request (the other type, `json`, is JSON-RPC)
  - `auth="none"`: anyone can call it, with no login
  - `csrf=False`: no CSRF token is needed (for calls from outside the browser, like Postman)
- Opening `http://localhost:8069/api/test` runs the method. Returning nothing gives an empty 200 page.
- `print` output from Odoo may show late in the watcher log, because it's buffered. `print(..., flush=True)` shows it right away.

## Lesson 36: API endpoint to create a property (`4ddb97d`, 2026-12-13)

- **`POST /v1/property`**: a `type="http"` route that reads a JSON body and creates a property
  - `from odoo.http import request`: the current request
  - `request.httprequest.data.decode()` gives the raw body as text, and `json.loads(...)` turns it into a dict of values
  - `request.env["property"].sudo().create(vals)`
  - `request.make_json_response({...}, status=200)` sends a JSON answer with a status code
- **`auth="none"` means no user**, so access rights apply to nobody: a plain `create` gives "AccessError: You are not allowed to create 'Property Record'". **`sudo()`** skips access rights and record rules.
- Without a logged-in user there's no current company, so `next_by_code` doesn't find the company's sequence: properties created through the API get an empty `ref`
- Mistake I made: a bad indent in the controller file: "IndentationError: unexpected unindent", and Odoo wouldn't start

## Lesson 37: API validation, a JSON route, and updating with PUT (`ea7deda`, 2026-12-14)

- **Validation before create:** if `name` is missing, return `{"message": "Name is required"}` with `status=400`
- **`try/except` around the create:** an error returns `{"message": error}` with 400, instead of a 500 page. Success returns 201 with the new `id` and `name`.
  - `make_json_response` turns objects it can't serialize, like the exception, into text
- **Status codes:** 200 OK, 201 created, 400 bad input, 404 not found. 202 means "accepted, will be done later", so it's wrong for an update that's already done.
- **`type="json"` route** (`/v1/property/json`): Odoo wraps whatever you return in a JSON-RPC envelope: `{"jsonrpc": "2.0", "id": null, "result": [...]}`
- **Update: `PUT /v1/property/<int:property_id>`**
  - `<int:property_id>` in the URL becomes a **method argument**: `def update_property(self, property_id)`. Leave it out and every call fails.
  - `search([("id", "=", property_id)])` finds the record. If there's none, return 404 "ID does not exist".
  - `json.loads(body)` and then `record.write(vals)`, followed by a success response. Without a `return`, the caller gets an empty 200.
- **Model `create` vs API endpoint:** they're layers, not alternatives. The API calls `create`, which runs the model's `create` override. Business rules go in the model, and controllers stay thin. With `@api.model_create_multi`, `create` gets a **list** of dicts (`vals_list`).

## Lesson 38: Arabic translations, and fetching a property by id (`89063d6`, 2026-12-14)

- **Translations live in `i18n/`:**
  - `app_one.pot`: the template, every translatable text in the module, exported from Odoo (Settings, then Translations, then Export)
  - `ar_001.po`: a copy of the template with `msgstr` filled in Arabic for each `msgid`. The file name is the **language code**.
  - Odoo loads `.po` files on module install or upgrade, for languages that are installed. The watcher doesn't watch `.po` files, so save a `.py` or `.xml` file afterwards to reload them.
  - A multi-line `msgid` gets a multi-line `msgstr`: it starts with `""`, and each line is quoted
  - Labels, menus, groups, selections and view texts are translated automatically from the `.po`
- **`translate=True` on a field** (`name`) makes its **data** translatable: each language can store its own value for each record
- **`GET /v1/property/<int:property_id>`:** finds the record, returns 404 if there's none, otherwise `make_json_response({"id": ..., "name": ...})`
  - The same URL can have different methods (`GET`, `PUT`) on different routes
- Mistake I made: the parameter named `property` while the URL variable is `property_id`: "unexpected keyword argument". Odoo passes URL variables **by name**.

## Lesson 39: Deleting a property through the API (`74814f1`, 2026-12-14)

- **`DELETE /v1/property/<int:property_id>`:** find the record, return 404 if there's none, otherwise `record.unlink()` and a success message
- Mistake I made: I named the delete method `fetch_property`, the same as the GET method. In a Python class, a second method with the same name **replaces** the first, so the GET route disappeared and returned "405 Method Not Allowed". Every route method needs its own name.
- Keep response keys consistent (`"message"`, not sometimes `"Message"`), so callers can read the same key

## Lesson 40: Listing properties with a filter from the URL (`f4cc76a`, 2026-12-14)

- **`GET /v1/property/`** returns every property as a JSON list. `?state=draft` filters it.
  - Reading the query string: `parse_qs(request.httprequest.query_string.decode("utf-8"))` gives a dict of **lists**, like `{"state": ["draft"]}`, so take `[0]`
  - Building the domain: start with `[]`, then `domain += [("state", "=", value)]` only if the parameter was sent
  - No results: 404 "no properties"
  - The answer: `[{"id": p.id, "name": p.name} for p in properties]`
- Mistakes I made:
  - `domain += "draft"` adds a **string** to a list, which splits it into letters: "string index out of range". A domain needs `(field, operator, value)` tuples.
  - `[ {...} ] for p in properties`, with the `for` **outside** the brackets, is a generator, not a list. The API answered `"<generator object ...>"`. The `for` goes inside: `[ {...} for p in properties ]`.

## Lesson 41: Response helpers for the API (`0066afd`, 2026-12-20)

- **Two module-level functions** in the controller file, so every endpoint answers in the same shape:
  - `valid_response(data, status=200)` returns `{"message": "Successful", "data": data}`
  - `invalid_response(error, status=400)` returns `{"error": error}`
  - **Defaults** on `status` let callers leave it out. Without them, `valid_response({...})` failed with "missing 1 required positional argument: 'status'".
- Pass a **plain string** as the error, because the helper already adds the `"error"` key. Passing `{"message": ...}` nests it as `{"error": {"message": ...}}`.
- Exceptions go through `str(error)`
- Mistake I made: the key `"Messsage "` had three s's and a trailing space. A JSON key must be typed exactly by callers, so typos and spaces matter.

## Lesson 42: Pagination for the property list (`78eb2a3`, 2026-12-20)

- **Query parameters** `?page=2&limit=2`, read with `parse_qs` and turned into numbers with `int(...)`. The default limit is 5.
- **`offset = (page * limit) - limit`**: page 1 starts at 0, page 2 at `limit`, and so on
- **`search(domain, offset=offset, limit=limit, order="id desc")`** returns only that page, newest first
  - `limit=0` means **no limit** in Odoo, so it returns everything
- **`search_count(domain)`** gives the total number of matches, using the **same domain** so filters are counted correctly
- **Pagination info in the answer:** `page`, `limit`, `pages` = `ceil(count / limit)` (round **up**: 5 / 2 = 2.5, so 3 pages), and `count`
  - `valid_response` got an optional `pagination_info=None`, added to the body only when it's passed
  - `if limit else 1` avoids dividing by zero
- **Imports must match the call:** `import math` goes with `math.ceil(...)`, and `from math import ceil` goes with `ceil(...)`. Mistakes I made: no import at all ("name 'math' is not defined"), then `from math import ceil` while still calling `math.ceil`.
- A page past the end returns 404 "no properties"

## Lesson 43: Calling an API from Odoo with `requests` (`c798496`, 2026-12-20)

- **`import requests`**: the Python library for making HTTP calls from inside Odoo
- `get_properties` on the property model:
  - `response = requests.get("http://127.0.0.1:8069/v1/property", data=payload)`
  - `if response:` is true only for a 2xx status. A 404 counts as false, so a wrong URL fails **silently** (the method returns `None`).
  - `try/except` with `raise ValidationError(str(error))` shows connection errors to the user as a pop-up
  - For a GET, filters belong in the URL: `params={"state": "draft"}` becomes `?state=draft`. `data=` sends a body.
- **A header button** `name="get_properties" type="object"` runs it
  - A button only acts on a returned **action dict**. Returning `response.content` shows nothing: use `print` to see it.
- Mistake I made: calling `/v1/properties`, a URL that doesn't exist. The route is `/v1/property/`.

## Lesson 44: Creating a property with raw SQL (`12ed4ca`, 2026-12-20)

- **`request.env.cr`** is the database cursor. `cr.execute(query, params)` runs SQL directly, and `cr.fetchone()` reads one result row as a **tuple**, so use `res[0]` and `res[1]`, not `res.id`.
- `INSERT INTO property (cols) VALUES (%s, ...) RETURNING id, name`. The column names are built from the body's keys, and the values are passed as `%s` placeholders (safe from SQL injection).
  - The column names come straight from the request, so a real API should check them against the model's fields first
- **Raw SQL skips the ORM:** no defaults (`active`, `state`, `create_time` stay empty), no `create_uid`/`create_date`, no `ref` sequence, no Python constraints
  - With `active` empty, the record counts as archived, so the API's own GET answered 404 for it
- **Translated fields are JSON in the database.** `name` has `translate=True`, so its column stores `{"en_US": "..."}`. A plain string fails with "invalid input syntax for type json". Send `json.dumps({"en_US": name})`.
- **After a SQL error the transaction is broken.** Even if `except` catches it, Odoo's next query on the same connection fails ("current transaction is aborted"), and the request turns into a 500. The fix is `request.env.cr.rollback()` at the start of `except`.
- Testing tip: with curl or Postman, send the body as JSON (`Content-Type: application/json`, or raw → JSON). Otherwise Odoo reads it as a form.
- Mistake I made: `""""` (four quotes) at the end of the query string: "unterminated string literal"

## Lesson 45: Practice task 3, To-Do phase three (`7f84f4d`, 2026-12-24)

- **Sequence** `TS0000000001`: a `ref` field, `data/sequence.xml` (prefix `TS`, padding 10), and a `create` override with `next_by_code("todo_sequence")`
  - `company_id` `eval="False"` on the sequence, so tasks created through the API (no user, so no company) still get a number
- **Bulk assignment wizard** (`assign`, a TransientModel):
  - `task_ids` Many2many with `default=lambda self: self.env.context.get("active_ids")` holds the ticked tasks
  - `assign_to_id` Many2one to `res.partner`
  - Confirm runs `self.task_ids.write({"assign_to_id": self.assign_to_id.id})`
  - The act_window gets `binding_model_id ref="model_todo_task"`, so it shows in the list's ⚙ Action menu without a server action
  - **Many2one points to a model (table), not a field.** A One2many needs a Many2one back on the other model; a wizard uses a Many2many (its own link table)
- **Update lock:** a `write` override checks **before** `super().write()`. It raises a `ValidationError` for completed or closed tasks, unless `vals.get("status") == "closed"`.
  - It works everywhere: form, buttons, wizard, API
  - The cron searches `[("status", "not in", ["closed", "completed"])]`, so it doesn't hit the lock
  - A domain is `[ ( field, operator, value ) ]`: square brackets outside, round inside
- **Arabic:** Python messages wrapped in `_()` (from `odoo import _`) so the export picks them up. Then Settings → Translations → Export (empty template, PO) into `i18n/todo_app.pot`, copied to `ar_001.po` and filled in.
  - The browser can save it as `ar_001 (1).po`, and Odoo ignores that name
- **Groups:**
  - `security.xml` holds the category plus `task_manager` and `task_user`. It loads **before** the CSV.
  - CSV: manager `1,1,1,1`, user `1,1,0,0` (write is needed to mark tasks completed), each row with its own id
  - The record rule has `groups eval="[(4, ref('todo_app.task_user'))]"` and domain `[("assign_to_id", "=", user.partner_id.id)]`
  - `res.users` are login accounts and `res.partner` are contacts; each user has a contact in `partner_id`
- **REST API** (`controller/task_api.py`, with the helpers): `POST /v1/task` (201), `GET /v1/task/<int:task_id>`, `GET /v1/task` (`?status=`, `page`/`limit`), `PUT` and `DELETE` on `/v1/task/<int:task_id>`
  - `<int:task_id>` in the URL is passed to the method **by name**
  - The update lock also protects the API (400 with the message)
- Mistakes I made along the way:
  - `<record name=...>` instead of `id`
  - padding 9 instead of 10
  - `super(property, self)` copied from app_one
  - `ir.action.act_windows`
  - a bare `raise`
  - `vals.status` on a dict
  - `http.route` without `@`
  - `.encode()` instead of `.decode()`, and `json.load` instead of `json.loads`
  - `"todo_task"` instead of `"todo.task"` as a model name
  - duplicate CSV ids
  - a route URL without `<int:task_id>`
  - `if params.get("page")` used to read `limit`

## Lesson 46: Excel report with `xlsxwriter` (`59588a5`, 2026-12-25)

- **The flow:** a button in the list's `<header>` runs a Python method, the method returns a URL action, and a controller at that URL builds the file and sends it back
- **`property_xlsx_report`** returns `{"type": "ir.actions.act_url", "url": ..., "target": "new"}`. The ticked records come from `self.env.context.get("active_ids")` and are put in the URL.
- **The controller** (`reports/xlsx_property_report.py`) uses `type="http"` and `auth="user"`, so only logged-in users can download it
  - `<string:property_ids>` arrives as text like `"[1, 2]"`. `literal_eval` turns it into a real list for `browse(...)`.
- **Building the file:**
  - `io.BytesIO()` is a file in memory, so nothing is saved on disk
  - `xlsxwriter.Workbook(output, {"in_memory": True})`, then `add_worksheet("Properties")`
  - `add_format({...})` describes a style, and `worksheet.write(row, col, value, format)` fills one cell. Rows and columns start at 0.
  - `workbook.close()` must run before `output.getvalue()`
- **The answer:** `request.make_response(data, headers=[...])`. `Content-Disposition: attachment; filename=...` makes the browser download it, and `Content-Type` says it's an Excel file.
- Mistakes I made:
  - `xslsxwriter` instead of `xlsxwriter`: `ModuleNotFoundError`, and Odoo didn't start
  - `"bg-color"` instead of `"bg_color"` in the format

## Lesson 47: First OWL client action (`6a7d96f`, 2026-12-27)

- **OWL** is Odoo's JavaScript framework for the web client. A component is a JS class plus an XML template.
- **Files** in `static/src/components/listView/`: `listView.js`, `listView.xml` and `listView.css`, all listed in the manifest under `assets` → `web.assets_backend`
- **The JS file** starts with `/* @odoo-module */`, which lets it use `import`
  - `class ListViewAction extends Component` with `static template = "app_one.ListView"`
  - `registry.category("actions").add("app_one.action_list_view", ListViewAction)` registers it under a tag
- **The template:** `<t t-name="app_one.ListView">` inside `<templates>`. `t-name` must match `static template`.
- **Opening it from a menu:** an `ir.actions.client` record whose `tag` matches the registry name, and a `menuitem` that points to that action

## Lesson 48: Loading records into the OWL list (`df48810`, 2026-12-27)

- **`setup()`** runs first in a component's life cycle. State and services are prepared there.
- **`useState({records: []})`** makes the state reactive: when `this.state.records` changes, the template redraws itself
- **`useService("orm")`** gives access to the models from JavaScript
  - `await this.orm.searchRead("property", [], [])` takes the model, the domain and the fields. An empty domain means every record, and an empty field list means every field.
  - It's asynchronous, so it needs `async` / `await`. The table is empty at first and fills when the answer arrives.
- **In the template:**
  - `<t t-foreach="state.records" t-as="record" t-key="record.id">` repeats a row per record. OWL needs a unique `t-key`.
  - `<t t-esc="record.name" />` prints a value
- **CSS:** every rule starts with `.property-list`, so it doesn't change the other tables in Odoo

## Lesson 49: Loading records with the `rpc` service (`d928a88`, 2026-12-27)

- **`this.rpc = useService("rpc")`** in `setup()`, before `loadRecords()` is called
- **`await this.rpc("/web/dataset/call_kw", {...})`** calls any model method from JavaScript through Odoo's built-in route:
  - `model`: `"property"`
  - `method`: `"search_read"`
  - `args: [[]]`: the outer list holds the arguments, and the inner `[]` is the empty domain (every record)
  - `kwargs: {fields: ["id", "name", ...]}`: only the fields the table needs, plus `id` for `t-key`
- **`orm` or `rpc`:** `orm.searchRead(...)` is a shortcut that makes this same kind of call. `rpc` can also call your own `type="json"` controllers.
- Mistake I made: using `this.rpc(...)` without creating it in `setup()`, which gives `this.rpc is not a function`

## Lesson 50: Creating a record from an XML data file (`8609797`, 2026-12-27)

- **`data/data.xml`:** `<record id="property_01" model="property">` with one `<field name="...">` per value creates a real property when the module is installed or upgraded
- **It must be listed in the manifest** under `"data"`. Order matters: it goes after `data/sequence.xml`, because the `create` override uses that sequence for `ref`.
- **The normal rules still apply:** required fields, the unique name, and the `bedrooms` check
- **No duplicates on upgrade:** Odoo remembers the record by its id (`app_one.property_01`) and updates the same one
  - Each upgrade writes the XML values again, over any edits made in the app. `<data noupdate="1">` stops that.
- Mistake I made: forgetting the manifest line. Odoo gives no error, it just never reads the file.

## Lesson 51: Auto-refreshing the OWL list (`72d1a91`, 2026-12-27)

- **`setInterval(() => {this.loadRecords()}, 5000)`** in `setup()` reloads the records every 5 seconds, so changes made elsewhere show up without a refresh
  - The arrow function keeps `this` pointing to the component
- **`onWillUnmount(() => {clearInterval(this.intervalId)})`** stops the timer when the user leaves the page. Without it, the timer keeps calling the server, and each visit adds another one.
- Mistake I made: replacing the first `this.loadRecords()` with the timer. `setInterval` waits 5 seconds before its first run, so the table started empty. Keep both.

## Lesson 52: Creating and deleting from the OWL list (`ef55bc8`, 2026-12-27)

- **`createRecord`** calls `create` through `/web/dataset/call_kw` with `args: [{name: ..., postcode: ...}]`, then reloads the list
- **`deleteRecord(recordId)`** calls `unlink` with `args: [[recordId]]` (a list of ids), then reloads the list
- **Buttons in the template:**
  - `t-on-click="createRecord"` passes the method, so it runs only on a click
  - `t-on-click="deleteRecord.bind(this,record.id)"` fills in the row's id. `() => this.deleteRecord(record.id)` does the same.
- **`@api.model` on the Python `create` override** is needed for calls from JavaScript. Without it, Odoo treats the first argument as record ids: "create() missing 1 required positional argument: 'vals'".
- `name` has `size=10`, so "New Property" is saved as "New Proper". It must also be unique, so a second create fails until the first one is deleted.

## Lesson 53: An OWL form component (`177866b`, 2026-12-27)

- **`FormView`** in `static/src/components/formView/` (js, xml, css), with its three files listed in the manifest assets
- **`t-model="state.name"`** links an input to the state in both directions: typing updates the state, and changing the state updates the input
- **Save** calls `create` with the values from `this.state`. **Cancel** sets the three fields back to `""`, which empties the inputs.
- **An empty date must be sent as `false`:** `this.state.date || false`. An empty string gives "invalid input syntax for type date".
- **Component class names start with a capital letter.** OWL reads `<formView/>` as a plain HTML tag and `<FormView/>` as a component.
- The form isn't shown anywhere yet: the list view still has to import it and use it
- Mistakes I made:
  - `"@odoo.owl"` instead of `"@odoo/owl"`
  - the manifest paths pointed to `listView/` instead of `formView/`
  - calling `this.loadRecords()`, which belongs to the list component, not the form

## Lesson 54: Showing the form inside the list view (`9a9e62e`, 2026-12-28)

- **Using one component inside another** takes three steps:
  - import it: `import { FormView } from "@app_one/components/formView/formView"` (the path leaves out `static/src`)
  - register it: `static components = {FormView}`
  - place it in the template: `<FormView t-if="state.showCreateForm" />`
- **`toggleCreateForm()`** flips `this.state.showCreateForm` with `!`, so one button opens and closes the form
- **`t-if` / `t-else=""`** switch the button's text between "Close Form" and "Create Property". `t-else` takes no condition.
- After a save, the new row appears when the 5-second timer reloads the list
- Mistakes I made:
  - importing the component without placing its tag, so only the button's text changed
  - `<FormVIew>` instead of `<FormView>`: the tag must match the imported name exactly

## Lesson 55: Callback props between the form and the list (`b4b59b0`, 2026-12-28)

- **A child component talks to its parent through function props.** The list passes the functions, and the form calls them:
  - in the list template: `<FormView onRecordCreated.bind="onRecordCreated" onCancel.bind="toggleCreateForm" />`
  - in the form: `static props = {onRecordCreated : Function, onCancel : Function}`
  - after saving: `this.props.onRecordCreated()`. In `cancel()`: `this.props.onCancel()`.
- **`.bind`** keeps `this` pointing to the list component inside its own functions
- **The state stays with its owner.** `showCreateForm` is in the list's state, so the form only reports what happened, and the list closes the form and reloads.
- If the save fails, `onRecordCreated` never runs, so the form stays open with what was typed
- Props are for a parent and its child. Services (`useService`) are Odoo's dependency injection, for things the whole app shares.

---

## Dev workflow lessons (from working with Claude)

- Views live in the database: after editing XML, upgrade with `-u app_one`, or run with `--dev=xml`
  - `--dev=xml` only re-reads views that are already installed; a new XML file or a new view record needs `-u app_one` (adding new fields needs it too)
- New or changed fields need a module upgrade
  - Otherwise you get `psycopg2.errors.UndefinedColumn: column ... does not exist`
- Dev mode command: `.\start-odoo.ps1 -u app_one '--dev=xml,reload'`
  - Keep the quotes in PowerShell
  - `reload` restarts Odoo when a `.py` file changes, but it does not upgrade the module
- Use `required=True`, not `required=1`, in Python
- Give each model a `_description` to avoid warnings
- Formatting:
  - Prettier formats XML and Markdown (`npm run format`)
  - Ruff formats Python on save
- Depending on other modules (`"depends": [...]` in the manifest):
  - This setup is Odoo 17 Community, so Enterprise-only modules like `account_accountant` don't exist; use `account` instead
  - If a dependency is missing, Odoo skips the whole module and the UI breaks with "Missing model ..."
  - "Update Apps List" only finds modules; upgrading the module (`-u app_one`) installs the new dependencies
  - Run that upgrade without `reload` (`.\start-odoo.ps1 -u app_one '--dev=xml'`), or the auto-reload restarts Odoo mid-install and drops `-u`
