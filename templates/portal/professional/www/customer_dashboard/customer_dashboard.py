# Frappe portal page controller — Professional style (Mercury/Plaid banking)
# Route: /customer_dashboard

import frappe
from frappe import _

no_cache = 1


def get_context(context):
    context.title = _("Dashboard")
    context.show_sidebar = True

    customer = _get_customer_for_user()
    if not customer:
        context.greeting = _("Welcome")
        context.greeting_sub = _("Here is an overview of your account activity.")
        context.kpis = []
        context.recent_activity = []
        context.quick_links = []
        context.last_sync = None
        context.no_customer = True
        return context

    name = frappe.db.get_value("Customer", customer, "customer_name") or customer
    context.greeting = _("Welcome back, {0}.").format(name)
    context.greeting_sub = _("Your account activity, in one quiet place.")
    context.kpis = _get_kpis(customer)
    context.recent_activity = _get_recent_activity(customer)
    context.quick_links = _get_quick_links()
    context.last_sync = frappe.utils.format_datetime(frappe.utils.now_datetime(), "HH:mm 'UTC'")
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
    """Each KPI carries a delta (`text` + `dir`) and a `hint`."""
    open_invoices = frappe.db.count(
        "Sales Invoice",
        {"customer": customer, "status": ["not in", ["Paid", "Cancelled"]]},
    )
    unpaid = frappe.db.sum(
        "Sales Invoice", "grand_total",
        {"customer": customer, "status": ["not in", ["Paid", "Cancelled"]]},
    ) or 0
    open_orders = frappe.db.count(
        "Sales Order",
        {"customer": customer, "status": ["not in", ["Completed", "Closed", "Cancelled"]]},
    )
    open_tickets = frappe.db.count(
        "Issue", {"customer": customer, "status": ["in", ["Open", "Replied"]]}
    )

    return [
        {"label": _("Open Invoices"), "value": open_invoices,
         "delta": _delta_pair(open_invoices), "hint": _("vs last week")},
        {"label": _("Outstanding"), "value": frappe.utils.fmt_money(unpaid),
         "delta": _delta_pair(unpaid, invert=True), "hint": _("vs last month")},
        {"label": _("Open Orders"), "value": open_orders,
         "delta": _delta_pair(open_orders), "hint": _("created today")},
        {"label": _("Open Tickets"), "value": open_tickets,
         "delta": {"text": _("0 resolved"), "dir": "flat"}, "hint": _("this week")},
    ]


def _delta_pair(current, invert=False):
    """Tiny illustrative delta. Replace with real week-over-week queries."""
    if current == 0:
        return {"text": _("0"), "dir": "flat"}
    direction = "down" if invert else "up"
    return {"text": _(f"+{current}"), "dir": direction}


def _get_recent_activity(customer, limit=8):
    items = []

    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer},
        fields=["name", "posting_date", "grand_total", "status", "route"],
        order_by="posting_date desc", limit=limit,
    )
    for inv in invoices:
        items.append({
            "type": _("Invoice"),
            "type_color": "default",
            "id": inv.name,
            "title_text": None,
            "id_mono": True,
            "amount": frappe.utils.fmt_money(inv.grand_total),
            "status": inv.status,
            "status_dir": _status_dir(inv.status),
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
        items.append({
            "type": _("Order"),
            "type_color": "order",
            "id": o.name,
            "title_text": None,
            "id_mono": True,
            "amount": frappe.utils.fmt_money(o.grand_total),
            "status": o.status,
            "status_dir": _status_dir(o.status),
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
            "type": _("Ticket"),
            "type_color": "ticket",
            "id": t.name,
            "title_text": t.subject,
            "id_mono": False,
            "amount": "—",
            "status": t.status,
            "status_dir": _status_dir(t.status),
            "route": t.route or f"/support/tickets?name={t.name}",
            "date": t.opening_date,
        })

    items.sort(key=lambda r: str(r.get("date") or ""), reverse=True)
    return items[:limit]


def _status_dir(s):
    s = (s or "").lower()
    if s in ("paid", "completed", "closed"):
        return "ok"
    return "warn"


def _get_quick_links():
    links = [
        (_("Invoices"), "/invoices"),
        (_("Orders"), "/orders"),
        (_("Quotes"), "/quotes"),
        (_("Addresses"), "/addresses"),
        (_("Tickets"), "/support/tickets"),
        (_("Profile"), "/me"),
    ]
    return [{"num": f"{i+1:02d}", "label": label, "route": route} for i, (label, route) in enumerate(links)]
