# Frappe Framework & ERPNext — Portal Templating Knowledge

> Reference for the Frappe/ERPNext developer agent. Captures how portals and
> customer-facing web pages are built so the agent can reuse the templates in
> `templates/portal/*`.

## What Frappe / ERPNext are

- **Frappe Framework** — full-stack, batteries-included web framework (Python +
  JavaScript) on MariaDB. Metadata is modeled as data, so DocTypes drive forms,
  lists, permissions, and views automatically. Ships with an admin UI ("Desk").
  Powers ERPNext.
- **ERPNext** — open-source ERP built on Frappe. Modules: Accounting, Stock/
  Inventory, Buying/Suppliers, Selling/Sales, Projects, HR/Payroll, Assets,
  Manufacturing, etc. Has customer/supplier portal & website features.

## Where portal/web pages live

Two surfaces, both Jinja-based:

### 1. `www/` pages — `.py` + `.html` pairs (the classic portal route)

A route like `/portal/invoices` is a folder/file under the app's `www/`:

```
myapp/www/portal/invoices/
    __init__.py
    invoices.py      # builds context (controller)
    invoices.html    # Jinja template (extends a base template)
```

- `invoices.py` exposes `get_context(context)` and may set module-level flags:
  - `no_cache = 1`
  - `base_template_path` (defaults to `templates/web.html`)
  - `sitemap` (for generators)
- `invoices.html` does `{% extends "templates/web.html" %}` and overrides
  blocks. **No** `base_template_path` needed in the html if using the default.

### 2. Web Template doctype — reusable Jinja components/sections

`Web Template` stores Jinja in a Code field (`options: "Jinja"`) plus a
`fields` table (props the template consumes). `type` is one of:
`Section`, `Component`, `Navbar`, `Footer`. Standard templates tie to a
`Module`. These are composed into web pages via Web Blocks / the website
builder and are the right unit for reusable, brandable UI pieces.

## Template inheritance — the block hierarchy

`templates/base.html` (the root HTML shell) defines these blocks:
`meta_block`, `title`, `favicon`, `head`, `head_include`, `style`, `banner`,
`navbar`, `content`, `footer`, `base_scripts`, `script`, `body_include`.

- `navbar` and `footer` are rendered via `web_block(...)` using
  `navbar_template` (default `'Standard Navbar'`) / `footer_template`
  (default `'Standard Footer'`).
- `content` block is where page templates plug in.

`templates/web.html` extends `base_template_path` and defines the page-level
blocks a portal page typically overrides:

| Block | Purpose |
|-------|---------|
| `content` | top-level content slot (from base) |
| `hero` | hero/banner region |
| `breadcrumbs` | breadcrumb include (`templates/includes/breadcrumbs.html`) |
| `page_container` | outer page wrapper |
| `header` | page heading (title area) |
| `header_actions` | action buttons next to header |
| `page_content` | main body — **the most commonly overridden block** |
| `page_footer` | page-level footer |
| `page_sidebar` | sidebar include (`templates/includes/web_sidebar.html`) |

Layout switches on context flags: `show_sidebar`, `sidebar_right`,
`full_width`, `columns`, `sidebar_columns`.

## Portal list pages — the `list_context` pattern

A portal list page (e.g. customer's invoices) is built with a controller that
returns a `list_context` dict and renders rows. Keys the framework supports:

- `title` — page title
- `filters` — frappe db filters for the query
- `get_list_fields` — fields to fetch
- `row_template` — Jinja template rendered **per row** (the list item card)
- `list_template` — template rendered for the whole list container
- `no_breadcrumbs`
- `introduction` / `list_footer` — optional intro/footer text

Per-row context includes: `doc`, `meta`, `list_view_fields`, `pathname`,
`route` (URL for the detail page). Pagination keys: `show_more`, `next_start`,
`txt` (search text).

Detail/single pages: the framework loads a Document by route; controller's
`get_context(context)` can enrich it. Access control: `allow_guest_to_view`
on the DocType meta gates guest access.

## Styling baseline

- Frappe ships **Bootstrap 5** + its own utility CSS in `frappe-web.bundle.js`.
- Portal pages can extend Bootstrap conventions or layer custom CSS via the
  `style` block, `Website Theme`, or a colocated `.css`/`<style>`.
- Branding (navbar/footer/logo/colors) is centralized in **Website Settings**
  and **Website Theme**; templates should read brand values from context
  rather than hard-coding colors where possible.

## Convention checklist for new portal templates

1. One route = one `www/` folder with `__init__.py`, `<name>.py`, `<name>.html`.
2. Controller returns `get_context(context)`; keep queries in Python, not
   templates.
3. HTML extends `templates/web.html`; override `page_content` (and `header`,
   `hero`, `breadcrumbs` as needed).
4. List pages: provide `row_template` (per-item card) + `list_template`.
5. Reusable sections → Web Template (Section/Component type) with a `fields`
   table so they're composable.
6. Respect `allow_guest_to_view` and Desk permissions for portal auth.
7. Keep file ≤ 300 lines, functions ≤ 50 lines (project code-quality limits).

## Status → color mapping (convention used across templates)

| Status group | Meaning | Color |
|--------------|---------|-------|
| paid / completed / closed | positive | green |
| open / unpaid | attention | red |
| replied | pending | amber (professional) |

Per-row status uses a `<status|lower|replace(' ','-')>` → CSS modifier
convention (e.g. `--paid`, `--open-orders`). Add more status variants by
extending the modifier rules in each style's `<style>` block.

## Sources

- Frappe intro: https://docs.frappe.io/framework/user/en/introduction
- ERPNext intro: https://docs.frappe.io/erpnext/introduction
- Framework source (templates/www): https://github.com/frappe/frappe
