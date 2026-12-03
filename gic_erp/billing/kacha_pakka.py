# Copyright (c) 2026, Gujranwala Incubation Center and contributors
# For license information, please see license.txt
"""Kacha / Pakka billing on Sales Invoice.

Pakka (Tax Invoice): the normal ERPNext invoice with taxes.
Kacha (Estimate Slip): an estimate / delivery memo with no sales tax lines. It is still a
real Sales Invoice: it posts to the ledger, updates stock and the customer's khata, and
shows in every report (filter by Bill Type). Whether sales tax applies to a sale is the
business's and its accountant's call; this only controls what is charged and printed.

Taxes are cleared on the server (before_validate), not just in the browser, so imports,
the API and old browser tabs follow the same rule.

Kacha slips are numbered in their own series (KCH-), so the Pakka tax invoice numbers
run without gaps. A Pakka bill that goes to FBR must carry sales tax, unless it is
ticked Zero-rated / Exempt.
"""

import frappe
from frappe import _
from frappe.utils import flt

from gic_erp.setup.custom_fields import KACHA, MODULE, NOT_KACHA, PAKKA

PROFILE = "GIC Industry Profile"

# Sales Invoice fields shown only on Pakka bills. depends_on Property Setters, so the
# standard fields themselves are untouched.
PAKKA_ONLY_FIELDS = (
	"taxes_section",  # tax template, tax category (also shipping rule, incoterm)
	"section_break_40",  # taxes table
	"section_break_43",  # total taxes
	"sec_tax_breakup",
	"tax_id",
	"company_tax_id",
)

KACHA_PRINT_FORMAT = "GIC Kacha Slip"
KACHA_SERIES = "KCH-.YYYY.-"
KACHA_RETURN_SERIES = "KCH-RET-.YYYY.-"
KACHA_PREFIX = "KCH-"


def kacha_enabled() -> bool:
	return bool(frappe.db.get_single_value(PROFILE, "enable_kacha_pakka_mode"))


def is_kacha(doc) -> bool:
	return doc.get("gic_bill_mode") == KACHA


def before_validate(doc, method=None):
	"""Sales Invoice hook. Runs before ERPNext's own validate calculates totals."""
	if not doc.get("gic_bill_mode"):
		doc.gic_bill_mode = PAKKA
	if is_kacha(doc) and not kacha_enabled():
		frappe.throw(
			_("Kacha bills are switched off in GIC Industry Profile. Use Pakka (Tax Invoice)."),
			title=_("Kacha Billing Off"),
		)
	if is_kacha(doc):
		clear_taxes(doc)


def before_insert(doc, method=None):
	"""Sales Invoice hook, before the name is given: Kacha slips get their own series."""
	if is_kacha(doc):
		doc.naming_series = KACHA_RETURN_SERIES if doc.get("is_return") else KACHA_SERIES
	elif (doc.get("naming_series") or "").startswith(KACHA_PREFIX):
		doc.naming_series = _pakka_series(doc)


def _pakka_series(doc) -> str:
	options = [
		o
		for o in (frappe.get_meta("Sales Invoice").get_field("naming_series").options or "").split("\n")
		if o and not o.startswith(KACHA_PREFIX)
	]
	returns = [o for o in options if "-RET-" in o]
	if doc.get("is_return") and returns:
		return returns[0]
	default = frappe.get_meta("Sales Invoice").get_field("naming_series").default
	if default in options and "-RET-" not in default:
		return default
	return next((o for o in options if "-RET-" not in o), options[0])


def validate(doc, method=None):
	"""Safety net: ERPNext can re-apply a default tax template during validate."""
	if is_kacha(doc) and doc.get("taxes"):
		clear_taxes(doc)
		doc.calculate_taxes_and_totals()
	_check_series_matches_mode(doc)


def _check_series_matches_mode(doc):
	"""A saved bill keeps its number, so its Bill Type cannot change afterwards.

	Compared with the saved Bill Type, not the name: amended bills (named after the
	original) and sites with their own Document Naming Rule keep working.
	"""
	if doc.is_new() or not doc.has_value_changed("gic_bill_mode"):
		return
	if (doc.get_doc_before_save() or frappe._dict()).get("gic_bill_mode"):
		frappe.throw(
			_(
				"Bill Type cannot be changed after the bill is saved: Kacha and Pakka bills are "
				"numbered separately. Make a new bill instead (Duplicate, then change Bill Type)."
			),
			title=_("Bill Type Locked"),
		)


def before_submit(doc, method=None):
	"""A Pakka bill reported to FBR must carry sales tax unless it is zero-rated."""
	from gic_erp.services.fbr_sync import needs_fbr

	if needs_fbr(doc) and not doc.get("gic_zero_rated") and not has_sales_tax(doc):
		frappe.throw(
			_(
				"This Pakka (Tax Invoice) has no sales tax. Choose the GST template in "
				"Sales Taxes and Charges, or tick Zero-rated / Exempt Sale if no tax is due."
			),
			title=_("Sales Tax Missing"),
		)


def has_sales_tax(doc) -> bool:
	"""Any tax row with an amount that is not income tax withheld (236G / 236H)."""
	from gic_erp.services.fbr_sync import WITHHOLDING_PATTERN

	return any(
		flt(t.get("tax_amount"))
		and not WITHHOLDING_PATTERN.search(f"{t.get('description') or ''} {t.get('account_head') or ''}")
		for t in doc.get("taxes") or []
	)


def clear_taxes(doc):
	doc.taxes_and_charges = None
	doc.tax_category = None
	doc.set("taxes", [])


def ensure_bill_mode_setup():
	"""Property Setters hiding tax fields on Kacha bills. Idempotent."""
	for fieldname in PAKKA_ONLY_FIELDS:
		if not frappe.get_meta("Sales Invoice").get_field(fieldname):
			continue  # renamed or removed in a future ERPNext version
		name = f"Sales Invoice-{fieldname}-depends_on"
		values = {
			"doctype_or_field": "DocField",
			"doc_type": "Sales Invoice",
			"field_name": fieldname,
			"property": "depends_on",
			"property_type": "Data",
			"value": NOT_KACHA,
			"module": MODULE,
		}
		if frappe.db.exists("Property Setter", name):
			frappe.db.set_value("Property Setter", name, values)
		else:
			frappe.get_doc({"doctype": "Property Setter", "is_system_generated": 0, **values}).insert(
				ignore_permissions=True
			)
	_ensure_kacha_series_option()
	frappe.clear_cache(doctype="Sales Invoice")


def _ensure_kacha_series_option():
	"""Add the KCH- series to Sales Invoice's naming_series options, keeping existing ones."""
	field = frappe.get_meta("Sales Invoice").get_field("naming_series")
	options = [o for o in (field.options or "").split("\n") if o]
	missing = [s for s in (KACHA_SERIES, KACHA_RETURN_SERIES) if s not in options]
	if not missing:
		return
	value = "\n".join(options + missing)
	name = "Sales Invoice-naming_series-options"
	values = {
		"doctype_or_field": "DocField",
		"doc_type": "Sales Invoice",
		"field_name": "naming_series",
		"property": "options",
		"property_type": "Text",
		"value": value,
		# No module: not exported as a fixture, so one site's series list is never
		# shipped over another site's own series.
	}
	if frappe.db.exists("Property Setter", name):
		frappe.db.set_value("Property Setter", name, values)
	else:
		frappe.get_doc({"doctype": "Property Setter", "is_system_generated": 0, **values}).insert(
			ignore_permissions=True
		)
