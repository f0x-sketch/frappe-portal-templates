# Frappe portal page controller — Cool & Engaging style
# Route: /customer_dashboard
#
# Same controller pattern; the flair is all in the template. The controller adds
# a couple of extras (emoji avatars, gradient picks) to let the template pop.

import frappe
from frappe import _

no_cache = 1

# Rotating gradient backgrounds for KPI cards — deterministic by index.
_GRADIENTS = [
    "linear-gradient(135deg,#6366f1 0%,#8b5cf6 100%)",
    "linear-gradient(135deg,#ec4899 0%,#f43f5e 100%)",
    "linear-gradient(135deg,#f59e0b 0%,#f97316 100%)",
    "linear-gradient(135deg,#10b981 0%,#06b6d4 100%)",
]


def get_context(context):
    context.title = _("Dashboard")
    context.show_sidebar = True

    customer = _get_customer_for_user()
    if not customer:
        context.greeting = _("Welcome")
        context.emoji = "wave"
        context.kpis = []
        context.recent_activity = []
        context.quick_links = []
        context.no_customer = True
        return context

    name = frappe.db.get_value("Customer", customer, "customer_name") or customer
    context.greeting = _("Hey {0}!").format(name.split()[0])
    context.emoji = "sparkles"
    context.kpis = _get_kpis(customer)
    context.recent_activity = _get_recent_activity(customer)
    context.quick_links = _get_quick_links()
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

    kpis = [
        {"label": _("Invoices"), "value": open_invoices, "emoji": "receipt"},
        {"label": _("Outstanding"), "value": frappe.utils.fmt_money(unpaid_total), "emoji": "wallet"},
        {"label": _("Orders"), "value": open_orders, "emoji": "truck"},
        {"label": _("Tickets"), "value": open_tickets, "emoji": "lifebuoy"},
    ]
    for i, kpi in enumerate(kpis):
        kpi["gradient"] = _GRADIENTS[i % len(_GRADIENTS)]
    return kpis


def _get_recent_activity(customer, limit=6):
    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer},
        fields=["name", "posting_date", "grand_total", "status", "route"],
        order_by="posting_date desc",
        limit=limit,
    )
    return [
        {
            "title": inv.name,
            "date": inv.posting_date,
            "status": inv.status,
            "route": inv.route or f"/invoices?name={inv.name}",
            "amount": frappe.utils.fmt_money(inv.grand_total),
        }
        for inv in invoices
    ]


def _get_quick_links():
    return [
        {"label": _("Invoices"), "route": "/invoices", "emoji": "receipt"},
        {"label": _("Orders"), "route": "/orders", "emoji": "truck"},
        {"label": _("Quotes"), "route": "/quotes", "emoji": "doc"},
        {"label": _("Tickets"), "route": "/support/tickets", "emoji": "lifebuoy"},
        {"label": _("Profile"), "route": "/me", "emoji": "user"},
    ]
