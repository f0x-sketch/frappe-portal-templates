# Frappe portal page controller — Professional style
# Route: /customer_dashboard
#
# Builds the context for a generic customer dashboard:
#   greeting, KPI cards, recent activity list, quick links.
#
# Conventions:
#   - Keep all DB queries here (Python), never in the template.
#   - Return get_context(context); merge your dict into context.
#   - Respect Desk/portal permissions; do not expose data the user can't see.

import frappe
from frappe import _

no_cache = 1


def get_context(context):
    """Enrich the page context with dashboard data."""
    context.title = _("Dashboard")
    context.show_sidebar = True

    customer = _get_customer_for_user()
    if not customer:
        context.greeting = _("Welcome")
        context.kpis = []
        context.recent_activity = []
        context.quick_links = []
        context.no_customer = True
        return context

    context.greeting = _("Welcome back, {0}").format(
        frappe.db.get_value("Customer", customer, "customer_name") or customer
    )
    context.kpis = _get_kpis(customer)
    context.recent_activity = _get_recent_activity(customer)
    context.quick_links = _get_quick_links()
    context.no_customer = False
    return context


def _get_customer_for_user():
    """Resolve the Customer linked to the current portal user."""
    user = frappe.session.user
    if user == "Guest":
        return None
    contact_name = frappe.db.get_value("Contact", {"user": user})
    if not contact_name:
        return None
    link = frappe.db.get_value(
        "Dynamic Link",
        {"link_doctype": "Customer", "parenttype": "Contact", "parent": contact_name},
        "link_name",
    )
    return link


def _get_kpis(customer):
    """Four headline numbers for the dashboard. Adjust queries to real doctypes."""
    open_invoices = frappe.db.count(
        "Sales Invoice",
        {"customer": customer, "status": ["not in", ["Paid", "Cancelled"]]},
    )
    unpaid_total = frappe.db.sum(
        "Sales Invoice",
        "grand_total",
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
        {"label": _("Open Invoices"), "value": open_invoices, "hint": _("Awaiting payment")},
        {
            "label": _("Outstanding"),
            "value": frappe.utils.fmt_money(unpaid_total),
            "hint": _("Total due"),
        },
        {"label": _("Open Orders"), "value": open_orders, "hint": _("In progress")},
        {"label": _("Open Tickets"), "value": open_tickets, "hint": _("Support requests")},
    ]


def _get_recent_activity(customer, limit=8):
    """Recent mixed activity for the activity stream."""
    items = []

    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer},
        fields=["name", "posting_date", "grand_total", "status", "route"],
        order_by="posting_date desc",
        limit=limit,
    )
    for inv in invoices:
        items.append(
            {
                "type": _("Invoice"),
                "title": inv.name,
                "date": inv.posting_date,
                "status": inv.status,
                "route": inv.route or f"/invoices?name={inv.name}",
                "amount": frappe.utils.fmt_money(inv.grand_total),
            }
        )

    tickets = frappe.get_all(
        "Issue",
        filters={"customer": customer},
        fields=["name", "subject", "opening_date", "status", "route"],
        order_by="opening_date desc",
        limit=limit,
    )
    for t in tickets:
        items.append(
            {
                "type": _("Ticket"),
                "title": t.subject,
                "date": t.opening_date,
                "status": t.status,
                "route": t.route or f"/support/tickets?name={t.name}",
                "amount": None,
            }
        )

    items.sort(key=lambda r: str(r.get("date") or ""), reverse=True)
    return items[:limit]


def _get_quick_links():
    """Primary navigation shortcuts."""
    return [
        {"label": _("Invoices"), "route": "/invoices", "icon": "file-text"},
        {"label": _("Orders"), "route": "/orders", "icon": "shopping-cart"},
        {"label": _("Quotes"), "route": "/quotes", "icon": "file"},
        {"label": _("Addresses"), "route": "/addresses", "icon": "map-pin"},
        {"label": _("Tickets"), "route": "/support/tickets", "icon": "life-buoy"},
        {"label": _("Profile"), "route": "/me", "icon": "user"},
    ]
