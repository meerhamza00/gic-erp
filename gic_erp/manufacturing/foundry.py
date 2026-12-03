# Copyright (c) 2026, Gujranwala Incubation Center and contributors
# For license information, please see license.txt
"""Foundry burning loss on Stock Entry.

burning_loss_kg = gross_metal_issued - finished_goods_weight - scrap_recovered
burning_loss_pct = burning_loss_kg / gross_metal_issued * 100

Finished goods are usually counted in pieces (karahis, cookers), so their weight is
derived per row: stock_uom Kg -> stock qty; otherwise Item.weight_per_unit (Kg or Gram).
If any finished row has no known weight, the user enters Finished Goods Weight manually.

On a Manufacture entry the melt also moves stock (apply_melt_to_stock, before ERPNext
values the entry): the metal row issues the full gross weight, not the BOM quantity,
and the recovered scrap comes back into stock as the Scrap Item. ERPNext then charges
the burnt metal to the finished goods: their cost = metal issued - scrap value.
"""

import frappe
from frappe import _
from frappe.utils import flt

BURNING_LOSS_ALERT_PCT = 5.0
KG_FACTOR = {"Kg": 1.0, "Kilogram": 1.0, "Gram": 0.001, "Gm": 0.001}
PRECISION = 3


def apply_melt_to_stock(doc, method=None):
	"""Stock Entry before_validate hook: make a Manufacture melt's rows match its weights."""
	if not doc.get("gic_is_foundry_melt") or doc.get("purpose") != "Manufacture":
		return
	gross = flt(doc.gic_gross_metal_weight, PRECISION)
	scrap = flt(doc.gic_scrap_recovered, PRECISION)
	if gross <= 0:
		return  # validate_burning_loss asks for it

	metal = [r for r in doc.get("items") or [] if _is_metal_issue(r)]
	if not metal:
		frappe.throw(
			_("Add the metal you melted (an item stocked in Kg) as a raw material row."),
			title=_("Burning Loss"),
		)
	if len(metal) == 1:
		row = metal[0]
		factor = KG_FACTOR[_stock_uom(row)] * flt(row.get("conversion_factor") or 1)
		row.qty = flt(gross / factor, PRECISION)
		row.transfer_qty = flt(row.qty * flt(row.get("conversion_factor") or 1), PRECISION)
	else:
		issued = flt(sum(_row_kg(r) for r in metal), PRECISION)
		if abs(issued - gross) > 0.001:
			frappe.throw(
				_(
					"The metal rows issue {0} Kg but Gross Metal Issued is {1} Kg. "
					"Make the rows add up to the gross weight."
				).format(issued, gross),
				title=_("Burning Loss"),
			)

	_set_scrap_row(doc, scrap, metal[0].get("s_warehouse") or doc.get("from_warehouse"))


def _is_metal_issue(row) -> bool:
	return bool(row.get("s_warehouse") and not row.get("t_warehouse")) and _stock_uom(row) in KG_FACTOR


def _stock_uom(row) -> str | None:
	return row.get("stock_uom") or frappe.db.get_value("Item", row.item_code, "stock_uom")


def _row_kg(row) -> float:
	qty = flt(row.get("qty")) * flt(row.get("conversion_factor") or 1)
	return qty * KG_FACTOR[_stock_uom(row)]


def _set_scrap_row(doc, scrap: float, warehouse: str | None):
	item = doc.get("gic_scrap_item")
	# The saved Scrap Item too: if it was changed or cleared, its old row must go.
	saved = None if doc.is_new() else frappe.db.get_value(doc.doctype, doc.name, "gic_scrap_item")
	ours = {i for i in (item, saved) if i}
	rows = [
		r
		for r in doc.get("items") or []
		if r.item_code in ours and r.get("t_warehouse") and not r.get("s_warehouse")
	]
	for stale in [r for r in rows if r.item_code != item]:
		doc.remove(stale)
		rows.remove(stale)
	if scrap <= 0:
		for r in rows:
			doc.remove(r)
		return
	if not item:
		frappe.throw(
			_(
				"Choose the Scrap Item (e.g. Aluminium Scrap) so the {0} Kg recovered goes back into stock."
			).format(scrap),
			title=_("Burning Loss"),
		)
	uom = frappe.db.get_value("Item", item, "stock_uom")
	if uom not in KG_FACTOR:
		frappe.throw(_("Scrap Item {0} must be stocked in Kg.").format(item), title=_("Burning Loss"))
	qty = flt(scrap / KG_FACTOR[uom], PRECISION)
	row = rows[0] if rows else doc.append("items", {"item_code": item})
	for extra in rows[1:]:
		doc.remove(extra)
	row.update(
		{
			"qty": qty,
			"transfer_qty": qty,
			"conversion_factor": 1,
			"uom": uom,
			"stock_uom": uom,
			"s_warehouse": None,
			"t_warehouse": row.get("t_warehouse") or warehouse,
			"is_scrap_item": 1,
			"is_finished_item": 0,
		}
	)
	_move_before_finished(doc, row)


def _move_before_finished(doc, row):
	"""ERPNext values rows in table order and deducts scrap already valued from the finished
	goods' cost, so the scrap row must come before the first finished row."""
	items = doc.items
	finished = next((i for i, r in enumerate(items) if r.get("is_finished_item")), None)
	current = items.index(row)
	if finished is not None and current > finished:
		items.insert(finished, items.pop(current))
		for idx, r in enumerate(items, start=1):
			r.idx = idx


def validate_burning_loss(doc, method=None):
	"""Stock Entry validate hook."""
	if not doc.get("gic_is_foundry_melt"):
		for field in ("gic_burning_loss_qty", "gic_burning_loss_pct"):
			doc.set(field, 0)
		return

	gross = flt(doc.gic_gross_metal_weight, PRECISION)
	scrap = flt(doc.gic_scrap_recovered, PRECISION)

	if gross <= 0:
		frappe.throw(_("Enter the Gross Metal Issued (Kg) for this melt."), title=_("Burning Loss"))
	if scrap < 0 or flt(doc.gic_finished_weight) < 0:
		frappe.throw(_("Weights cannot be negative."), title=_("Burning Loss"))

	auto_weight = finished_goods_weight(doc)
	if auto_weight is not None:
		doc.gic_finished_weight = auto_weight
	elif not flt(doc.gic_finished_weight):
		doc.gic_burning_loss_qty = 0
		doc.gic_burning_loss_pct = 0
		frappe.msgprint(
			_(
				"Burning loss not calculated: some finished items have no weight. "
				"Enter Finished Goods Weight (Kg), or set Weight Per Unit on those Items."
			),
			title=_("Burning Loss"),
			indicator="orange",
		)
		return

	finished = flt(doc.gic_finished_weight, PRECISION)
	loss = flt(gross - finished - scrap, PRECISION)
	if loss < 0:
		frappe.throw(
			_(
				"Finished goods ({0} Kg) plus scrap ({1} Kg) is more than the metal issued ({2} Kg). "
				"Please check the weights."
			).format(finished, scrap, gross),
			title=_("Burning Loss"),
		)

	doc.gic_burning_loss_qty = loss
	doc.gic_burning_loss_pct = flt(loss / gross * 100, 2)

	if doc.gic_burning_loss_pct > BURNING_LOSS_ALERT_PCT:
		frappe.msgprint(
			_("High burning loss: {0}% ({1} Kg). Normal is up to {2}%.").format(
				doc.gic_burning_loss_pct, loss, BURNING_LOSS_ALERT_PCT
			),
			title=_("Burning Loss Alert"),
			indicator="red",
		)


def finished_rows(doc) -> list:
	"""Finished-goods rows: flagged finished items, else incoming non-scrap rows."""
	rows = doc.get("items") or []
	flagged = [r for r in rows if r.get("is_finished_item")]
	if flagged:
		return flagged
	return [r for r in rows if r.get("t_warehouse") and not r.get("is_scrap_item")]


def finished_goods_weight(doc) -> float | None:
	"""Total Kg of finished goods, or None if any finished row's weight is unknown."""
	total = 0.0
	for row in finished_rows(doc):
		row_kg = _row_weight_kg(row)
		if row_kg is None:
			return None
		total += row_kg
	return flt(total, PRECISION)


def _row_weight_kg(row) -> float | None:
	stock_qty = flt(row.get("transfer_qty")) or flt(row.get("qty")) * flt(row.get("conversion_factor") or 1)
	stock_uom = row.get("stock_uom") or frappe.db.get_value("Item", row.item_code, "stock_uom")
	if stock_uom in KG_FACTOR:
		return stock_qty * KG_FACTOR[stock_uom]

	weight, weight_uom = frappe.db.get_value("Item", row.item_code, ["weight_per_unit", "weight_uom"]) or (
		0,
		None,
	)
	if flt(weight) > 0 and weight_uom in KG_FACTOR:
		return stock_qty * flt(weight) * KG_FACTOR[weight_uom]
	return None
