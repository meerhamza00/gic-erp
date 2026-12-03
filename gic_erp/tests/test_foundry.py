# Copyright (c) 2026, Gujranwala Incubation Center and contributors
# For license information, please see license.txt
"""Milestone 3: foundry burning loss on Stock Entry."""

import frappe
from frappe.tests.utils import FrappeTestCase

from gic_erp.manufacturing.foundry import BURNING_LOSS_ALERT_PCT, apply_melt_to_stock, validate_burning_loss
from gic_erp.tests.utils import PREFIX, company, make_item, warehouse

INGOT = f"{PREFIX} Aluminium Ingot"  # stocked in Kg
KARAHI = f"{PREFIX} Karahi 28cm"  # pieces, 1.2 Kg each
NO_WEIGHT = f"{PREFIX} Unweighed Part"  # pieces, no weight set
SCRAP = f"{PREFIX} Aluminium Scrap"  # Kg, valued below the ingot
SCRAP_2 = f"{PREFIX} Mixed Scrap"  # Kg, a second scrap item


def _melt(rows, gross, scrap=0.0, finished_weight=0.0):
	doc = frappe.new_doc("Stock Entry")
	doc.company = company()
	doc.gic_is_foundry_melt = 1
	doc.gic_gross_metal_weight = gross
	doc.gic_scrap_recovered = scrap
	doc.gic_finished_weight = finished_weight
	for item_code, qty, uom in rows:
		doc.append(
			"items",
			{
				"item_code": item_code,
				"qty": qty,
				"transfer_qty": qty,
				"conversion_factor": 1,
				"stock_uom": uom,
				"t_warehouse": warehouse("Finished Goods"),
			},
		)
	return doc


def _messages() -> str:
	return " ".join(str(m) for m in frappe.local.message_log)


class TestFoundryBurningLoss(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		make_item(INGOT, stock_uom="Kg")
		make_item(KARAHI, stock_uom="Nos", weight_per_unit=1.2, weight_uom="Kg")
		make_item(NO_WEIGHT, stock_uom="Nos")
		make_item(SCRAP, stock_uom="Kg", valuation_rate=450)

	def setUp(self):
		frappe.local.message_log = []

	def test_loss_from_kg_items(self):
		doc = _melt([(INGOT, 96, "Kg")], gross=100, scrap=1)
		validate_burning_loss(doc)
		self.assertEqual(doc.gic_finished_weight, 96)
		self.assertEqual(doc.gic_burning_loss_qty, 3)
		self.assertEqual(doc.gic_burning_loss_pct, 3)
		self.assertNotIn("High burning loss", _messages())

	def test_loss_from_piece_items_uses_weight_per_unit(self):
		doc = _melt([(KARAHI, 10, "Nos")], gross=15, scrap=1)  # 10 x 1.2 = 12 Kg
		validate_burning_loss(doc)
		self.assertAlmostEqual(doc.gic_finished_weight, 12)
		self.assertAlmostEqual(doc.gic_burning_loss_qty, 2)
		self.assertAlmostEqual(doc.gic_burning_loss_pct, 13.33)

	def test_high_loss_alerts_without_blocking(self):
		doc = _melt([(KARAHI, 10, "Nos")], gross=15, scrap=1)
		validate_burning_loss(doc)  # must not raise
		self.assertGreater(doc.gic_burning_loss_pct, BURNING_LOSS_ALERT_PCT)
		self.assertIn("High burning loss", _messages())

	def test_unknown_weight_skips_calculation_and_asks(self):
		doc = _melt([(NO_WEIGHT, 5, "Nos")], gross=10)
		validate_burning_loss(doc)
		self.assertEqual(doc.gic_burning_loss_qty, 0)
		self.assertIn("Finished Goods Weight", _messages())

	def test_manual_finished_weight_is_used_when_unknown(self):
		doc = _melt([(NO_WEIGHT, 5, "Nos")], gross=10, finished_weight=9)
		validate_burning_loss(doc)
		self.assertEqual(doc.gic_burning_loss_qty, 1)
		self.assertEqual(doc.gic_burning_loss_pct, 10)

	def test_output_more_than_input_is_rejected(self):
		doc = _melt([(INGOT, 99, "Kg")], gross=100, scrap=5)
		self.assertRaises(frappe.ValidationError, validate_burning_loss, doc)

	def test_missing_gross_weight_is_rejected(self):
		doc = _melt([(INGOT, 10, "Kg")], gross=0)
		self.assertRaises(frappe.ValidationError, validate_burning_loss, doc)

	def test_non_melt_entry_is_untouched(self):
		doc = _melt([(INGOT, 10, "Kg")], gross=0)
		doc.gic_is_foundry_melt = 0
		validate_burning_loss(doc)
		self.assertEqual(doc.gic_burning_loss_qty, 0)

	def test_hook_runs_on_real_stock_entry_save(self):
		doc = frappe.get_doc(
			{
				"doctype": "Stock Entry",
				"stock_entry_type": "Material Receipt",
				"company": company(),
				"gic_is_foundry_melt": 1,
				"gic_gross_metal_weight": 15,
				"gic_scrap_recovered": 1,
				"items": [
					{
						"item_code": KARAHI,
						"qty": 10,
						"basic_rate": 500,
						"t_warehouse": warehouse("Finished Goods"),
					}
				],
			}
		).insert()
		self.assertAlmostEqual(doc.gic_burning_loss_qty, 2)
		self.assertAlmostEqual(doc.gic_burning_loss_pct, 13.33)


def _receive_ingot(kg=500, rate=650):
	frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": "Material Receipt",
			"company": company(),
			"items": [{"item_code": INGOT, "qty": kg, "basic_rate": rate, "t_warehouse": warehouse()}],
		}
	).submit()


def _manufacture(gross, scrap, scrap_item=SCRAP, metal_rows=((INGOT, 120),)):
	"""100 karahis from BOM-style rows: the metal row carries the BOM quantity (1.2 Kg each)."""
	items = [{"item_code": code, "qty": qty, "s_warehouse": warehouse()} for code, qty in metal_rows]
	items.append(
		{"item_code": KARAHI, "qty": 100, "t_warehouse": warehouse("Finished Goods"), "is_finished_item": 1}
	)
	return frappe.get_doc(
		{
			"doctype": "Stock Entry",
			"stock_entry_type": "Manufacture",
			"company": company(),
			"fg_completed_qty": 100,
			"gic_is_foundry_melt": 1,
			"gic_gross_metal_weight": gross,
			"gic_scrap_recovered": scrap,
			"gic_scrap_item": scrap_item,
			"items": items,
		}
	)


class TestMeltMovesStock(FrappeTestCase):
	"""A Manufacture melt issues the gross metal, returns scrap, and costs the loss."""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		make_item(INGOT, stock_uom="Kg")
		make_item(KARAHI, stock_uom="Nos", weight_per_unit=1.2, weight_uom="Kg")
		make_item(SCRAP, stock_uom="Kg", valuation_rate=450)
		make_item(SCRAP_2, stock_uom="Kg", valuation_rate=300)
		_receive_ingot()

	def test_issues_gross_metal_and_returns_scrap(self):
		doc = _manufacture(gross=130, scrap=8).insert()
		metal = [r for r in doc.items if r.item_code == INGOT]
		scrap = [r for r in doc.items if r.item_code == SCRAP]
		karahi = next(r for r in doc.items if r.item_code == KARAHI)
		self.assertEqual([r.qty for r in metal], [130])  # not the BOM's 120
		self.assertEqual(len(scrap), 1)
		self.assertEqual(scrap[0].qty, 8)
		self.assertEqual(scrap[0].t_warehouse, warehouse())
		self.assertTrue(scrap[0].is_scrap_item)
		self.assertEqual(doc.gic_burning_loss_qty, 2)
		# The burnt 2 Kg is charged to the karahis: cost = metal issued - scrap value.
		self.assertAlmostEqual(karahi.basic_amount, metal[0].basic_amount - scrap[0].basic_amount, places=2)
		self.assertGreater(karahi.basic_amount, 120 * metal[0].basic_rate - scrap[0].basic_amount)

	def test_saving_twice_keeps_one_scrap_row(self):
		doc = _manufacture(gross=130, scrap=8).insert()
		doc.gic_scrap_recovered = 6
		doc.save()
		self.assertEqual([r.qty for r in doc.items if r.item_code == SCRAP], [6])

	def test_changing_the_scrap_item_moves_the_scrap(self):
		doc = _manufacture(gross=130, scrap=8).insert()
		doc.gic_scrap_item = SCRAP_2
		doc.save()
		scrap = [(r.item_code, r.qty) for r in doc.items if r.item_code in (SCRAP, SCRAP_2)]
		self.assertEqual(scrap, [(SCRAP_2, 8)])

	def test_clearing_scrap_removes_the_scrap_row(self):
		doc = _manufacture(gross=130, scrap=8).insert()
		doc.gic_scrap_recovered = 0
		doc.gic_scrap_item = None
		doc.save()
		self.assertFalse([r for r in doc.items if r.item_code == SCRAP])

	def test_scrap_needs_a_scrap_item(self):
		self.assertRaises(frappe.ValidationError, _manufacture(gross=130, scrap=8, scrap_item=None).insert)

	def test_no_scrap_adds_no_scrap_row(self):
		doc = _manufacture(gross=125, scrap=0, scrap_item=None).insert()
		self.assertFalse([r for r in doc.items if r.item_code == SCRAP])
		self.assertEqual(doc.gic_burning_loss_qty, 5)

	def test_several_metal_rows_must_add_up_to_gross(self):
		rows = ((INGOT, 60), (INGOT, 60))
		self.assertRaises(frappe.ValidationError, _manufacture(130, 8, metal_rows=rows).insert)
		doc = _manufacture(120, 0, scrap_item=None, metal_rows=rows).insert()
		self.assertEqual(sum(r.qty for r in doc.items if r.item_code == INGOT), 120)

	def test_material_receipt_melt_is_not_rewritten(self):
		doc = _melt([(INGOT, 96, "Kg")], gross=100, scrap=1)
		doc.purpose = "Material Receipt"
		apply_melt_to_stock(doc)
		self.assertEqual([r.qty for r in doc.items], [96])
