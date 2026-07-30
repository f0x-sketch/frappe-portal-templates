# Frappe Portal Templates

Reusable portal templates for the Frappe / ERPNext developer agent. Each style
renders the same customer-facing scenario — a **generic customer dashboard**
(greeting, KPI cards, recent activity list, quick links) — so you can compare
looks apples-to-apples and lift the one that fits the brand.

> Architecture & conventions: see `.pandaos/knowledge/knowledge-frappe-portal-templating.md`.

## The three styles

| Style | Folder | Vibe | Use when |
|-------|--------|------|----------|
| **Professional** | `professional/` | Corporate, restrained, high density. Slate/navy + single blue accent (#2563eb). Bordered cards, tabular numbers. | B2B, finance, enterprise portals where trust + density matter. |
| **Simple & Easy** | `simple/` | Minimal, generous whitespace, big tap targets, one soft accent. Plain language. | Consumer-facing, mobile-first, audiences who want clarity over polish. |
| **Cool & Engaging** | `cool/` | Vibrant, rounded 24px, gradient KPI cards, hover micro-interactions, inline SVG icons. | Modern SaaS, startups, brands that want personality and delight. |

## Two formats per style (pick by use case)

Each style ships in **both** forms:

### A) `www/` page — DB-backed, live route

```
<style>/www/customer_dashboard/
    __init__.py          # (create this: empty, marks the package)
    customer_dashboard.py    # controller: get_context() + queries
    customer_dashboard.html  # Jinja, extends templates/web.html
    activity_row.html        # row_template (included per list item)
```
- Route becomes `/customer_dashboard`.
- The Python controller runs real Frappe queries (Sales Invoice, Sales Order,
  Issue) scoped to the logged-in customer. **Use this when data must be live.**
- Drop the folder into your app's `www/` directory. Add an empty `__init__.py`
  if your app requires the package marker.

### B) `web_template/` — composable Section

```
<style>/web_template/
    customer_dashboard_section.html   # self-contained Jinja section
    fields.json                       # Web Template field definitions
```
- A **Web Template** (doctype `Web Template`, `type: Section`). List data is
  supplied via JSON fields, not queries — so it's static/demo content ideal for
  the website builder and composable Web Blocks.
- To install: create a `Web Template` record, set `Template` (Jinja) to the
  `.html` content and add the fields from `fields.json` to the `Fields` table.

**Rule of thumb:** live customer data → `www/` page. Reusable, brandable,
builder-composed block → `web_template/`.

## File map

```
templates/portal/
├── README.md                      (this file)
├── professional/
│   ├── preview.html               (open in a browser — no Frappe needed)
│   ├── www/customer_dashboard/
│   │   ├── customer_dashboard.py
│   │   ├── customer_dashboard.html
│   │   └── activity_row.html
│   └── web_template/
│       ├── customer_dashboard_section.html
│       └── fields.json
├── simple/
│   ├── preview.html               (open in a browser — no Frappe needed)
│   ├── www/customer_dashboard/
│   │   ├── customer_dashboard.py
│   │   ├── customer_dashboard.html
│   │   └── activity_row.html
│   └── web_template/
│       ├── customer_dashboard_section.html
│       └── fields.json
└── cool/
    ├── preview.html               (open in a browser — no Frappe needed)
    ├── www/customer_dashboard/
    │   ├── customer_dashboard.py
    │   ├── customer_dashboard.html
    │   └── activity_row.html
    └── web_template/
        ├── customer_dashboard_section.html
        └── fields.json
```

> Each style folder also contains **`preview.html`** — a self-contained
> static-render version with demo data. Open it directly in a browser to
> see the look without a running Frappe instance. Same CSS and structure
> as the Jinja template, just with hard-coded sample rows.

## How the agent should use these

1. **Choose a style** by brand fit (table above).
2. **Choose a format** by data source: live DB → `www/`; builder-composed →
   `web_template/`.
3. **Copy the chosen style's folder** into the target app's `www/` (and/or
   create the Web Template record). Rename `customer_dashboard` to the real
   route if needed.
4. **Adapt the controller** (`customer_dashboard.py`) to the real doctypes and
   fields of the project. The queries are illustrative (Sales Invoice/Order/
   Issue) — swap in whatever the portal surfaces.
5. **Tune the look**: colors live in the `<style>` block at the bottom of each
   `.html`. Brand tokens (accent, radius, gradients) are the main levers. For
   `www/` pages, prefer reading brand values from Website Settings/Website
   Theme rather than hard-coding.
6. Keep within project code-quality limits (file ≤ 300 lines, function ≤ 50).

## Conventions followed (so the agent matches them)

- One route = one `www/` folder with `.py` + `.html` + a row template.
- `no_cache = 1`; `get_context(context)` returns enriched context.
- All DB access in Python, never in templates.
- HTML `{% extends "templates/web.html" %}` and overrides `page_content`
  (plus `header` where a hero is used).
- List rows are a separate included template (the `row_template` pattern).
- Empty/guest state is handled (no linked customer → friendly message).
- Status badges use a `<status|lower|replace(' ','-')>` → CSS modifier convention
  (`pro-status--paid`, `simple-pill--open`, `cool-chip--completed`).

## Status → color mapping (all styles)

| Status group | Meaning | Color |
|--------------|---------|-------|
| paid / completed / closed | positive | green |
| open / unpaid | attention | red |
| replied | pending | amber (professional) |

Add more status variants by extending the `--<status>` CSS rules.

## Notes & caveats

- `frappe.format_date`, `frappe.utils.fmt_money`, and the `_()` translation
  function are available in Frappe's Jinja context — used throughout.
- The customer-resolution helper (`_get_customer_for_user`) uses the
  Contact → Dynamic Link → Customer chain; adjust if the project links
  customers to users differently (e.g. a custom field on User).
- Inline SVG icons in the `cool` style keep it dependency-free; swap for a
  Frappe icon set if the project already bundles one.
