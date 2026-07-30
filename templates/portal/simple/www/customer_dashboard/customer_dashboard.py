# Frappe portal page controller — Simple style (Wise/N26 consumer fintech)
# Route: /customer_dashboard

import frappe
from frappe import _

no_cache = 1


def get_context(context):
    context.title = _("Dashboard")
    context.show_sidebar = True

    customer = _get_customer_for_user()
    if not customer:
        context.greeting = _("Hi there!")
        context.kpis = []
        context.recent_activity = []
        context.quick_links = []
        context.today_pill = ""
        context.no_customer = True
        return context

    name = frappe.db.get_value("Customer", customer, "customer_name") or customer
    context.greeting = _("Hi {0}!").format(name)
    context.kpis = _get_kpis(customer)
    context.recent_activity = _get_recent_activity(customer)
    context.quick_links = _get_quick_links()
    context.today_pill = frappe.utils.format_date(frappe.utils.now_datetime(), "EEEE, MMMM d")
    context.no_customer = False
    return context


def _get_customer_for_user():
    user = frappe.session.user
    if user == "Guest":
        return None
    contact_name = frappe.db.get_value("Contact", {"user": user})
    if not contact_name:
        return None
    return frappe.db.get_value(
        "Dynamic Link",
        {"link_doctype": "Customer", "parenttype": "Contact", "parent": contact_name},
        "link_name",
    )


def _get_kpis(customer):
    open_invoices = frappe.db.count(
        "Sales Invoice",
        {"customer": customer, "status": ["not in", ["Paid", "Cancelled"]]},
    )
    open_orders = frappe.db.count(
        "Sales Order",
        {"customer": customer, "status": ["not in", ["Completed", "Closed", "Cancelled"]]},
    )
    open_tickets = frappe.db.count(
        "Issue", {"customer": customer, "status": ["in", ["Open", "Replied"]]}
    )
    return [
        {"value": open_invoices, "label": _("Invoices"), "icon": "invoice",
         "color": "mint", "sub": _delta_phrase(open_invoices, "this week")},
        {"value": open_orders, "label": _("Orders"), "icon": "truck",
         "color": "apricot", "sub": _("In progress") if open_orders else _("All shipped")},
        {"value": open_tickets, "label": _("Tickets"), "icon": "lifebuoy",
         "color": "sky", "sub": _("Awaiting you") if open_tickets else _("You're all caught up")},
    ]


def _delta_phrase(n, window):
    return _(f"+{n} {window}") if n else _("No change {0}").format(window)


def _get_recent_activity(customer, limit=6):
    items = []

    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer},
        fields=["name", "posting_date", "grand_total", "status", "route"],
        order_by="posting_date desc", limit=limit,
    )
    for inv in invoices:
        s = (inv.status or "").lower()
        ok = s in ("paid", "completed", "closed")
        items.append({
            "kind": "Invoice", "kind_icon": "invoice", "id": inv.name,
            "sub": _("Invoice · {0}").format(frappe.utils.fmt_money(inv.grand_total)),
            "status": inv.status, "pill_dir": "ok" if ok else "warn",
            "route": inv.route or f"/invoices?name={inv.name}",
            "date": inv.posting_date,
        })

    orders = frappe.get_all(
        "Sales Order",
        filters={"customer": customer},
        fields=["name", "transaction_date", "grand_total", "status", "route"],
        order_by="transaction_date desc", limit=limit,
    )
    for o in orders:
        s = (o.status or "").lower()
        ok = s in ("completed", "closed")
        items.append({
            "kind": "Order", "kind_icon": "truck", "id": o.name,
            "sub": _("Order · {0}").format(frappe.utils.fmt_money(o.grand_total)),
            "status": o.status, "pill_dir": "ok" if ok else "warn",
            "route": o.route or f"/orders?name={o.name}",
            "date": o.transaction_date,
        })

    tickets = frappe.get_all(
        "Issue",
        filters={"customer": customer},
        fields=["name", "subject", "opening_date", "status", "route"],
        order_by="opening_date desc", limit=limit,
    )
    for t in tickets:
        items.append({
            "kind": t.subject, "kind_icon": "lifebuoy", "id": t.name,
            "sub": _("Support ticket"),
            "status": t.status, "pill_dir": "warn",
            "route": t.route or f"/support/tickets?name={t.name}",
            "date": t.opening_date,
        })

    items.sort(key=lambda r: str(r.get("date") or ""), reverse=True)
    return items[:limit]


def _get_quick_links():
    return [
        {"label": _("Invoices"), "route": "/invoices", "icon": "invoice", "color": "mint"},
        {"label": _("Orders"), "route": "/orders", "icon": "truck", "color": "apricot"},
        {"label": _("Support"), "route": "/support/tickets", "icon": "lifebuoy", "color": "sky"},
        {"label": _("My profile"), "route": "/me", "icon": "user", "color": "lilac"},
    ]
