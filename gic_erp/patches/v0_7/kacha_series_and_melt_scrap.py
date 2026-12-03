# Copyright (c) 2026, Gujranwala Incubation Center and contributors
# For license information, please see license.txt
"""Factory audit fixes for existing sites: Zero-rated and Scrap Item fields, KCH- series.

The KCH- series is appended to the site's own Sales Invoice series (not shipped as a
fixture), so a client's custom series are kept.
"""

from gic_erp.billing.kacha_pakka import ensure_bill_mode_setup
from gic_erp.setup.custom_fields import ensure_custom_fields


def execute():
	ensure_custom_fields()
	ensure_bill_mode_setup()
