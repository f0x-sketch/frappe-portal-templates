# Frappe portal page controller — Simple & Easy style
# Route: /customer_dashboard
#
# Same data shape as the professional variant; the difference is purely visual
# (handled in the .html). Kept intentionally small and readable — the "easy"
# style favours clarity and low cognitive load.

import frappe
from frappe import _

no_cache = 1


def get_context(context):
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

    context.greeting = _("Hi {0}").format(
        frappe.db.get_value("Customer", customer, "customer_name") or customer
    )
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
    open_orders = frappe.db.count(
        "Sales Order",
        {"customer": customer, "status": ["not in", ["Completed", "Closed", "Cancelled"]]},
    )
    open_tickets = frappe.db.count(
        "Issue", {"customer": customer, "status": ["in", ["Open", "Replied"]]}
    )
    return [
        {"label": _("Invoices"), "value": open_invoices},
        {"label": _("Orders"), "value": open_orders},
        {"label": _("Tickets"), "value": open_tickets},
    ]


def _get_recent_activity(customer, limit=5):
    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer},
        fields=["name", "posting_date", "status", "route"],
        order_by="posting_date desc",
        limit=limit,
    )
    return [
        {
            "title": inv.name,
            "date": inv.posting_date,
            "status": inv.status,
            "route": inv.route or f"/invoices?name={inv.name}",
        }
        for inv in invoices
    ]


def _get_quick_links():
    return [
        {"label": _("Invoices"), "route": "/invoices"},
        {"label": _("Orders"), "route": "/orders"},
        {"label": _("Tickets"), "route": "/support/tickets"},
        {"label": _("My profile"), "route": "/me"},
    ]
