app_name = "gic_erp"
app_title = "GICNEXT"
app_publisher = "Gujranwala Incubation Center"
app_description = "Plug-and-play modular ERP for Gujranwala SMEs, built on ERPNext v15"
app_email = "dev@gic.local"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "gic_erp",
# 		"logo": "/assets/gic_erp/logo.png",
# 		"title": "GIC ERP",
# 		"route": "/gic_erp",
# 		"has_permission": "gic_erp.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/gic_erp/css/gic_erp.css"
# app_include_js = "/assets/gic_erp/js/gic_erp.js"

# include js, css files in header of web template
# web_include_css = "/assets/gic_erp/css/gic_erp.css"
# web_include_js = "/assets/gic_erp/js/gic_erp.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "gic_erp/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "gic_erp/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "gic_erp.utils.jinja_methods",
# 	"filters": "gic_erp.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "gic_erp.install.before_install"
# after_install = "gic_erp.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "gic_erp.uninstall.before_uninstall"
# after_uninstall = "gic_erp.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "gic_erp.utils.before_app_install"
# after_app_install = "gic_erp.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "gic_erp.utils.before_app_uninstall"
# after_app_uninstall = "gic_erp.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "gic_erp.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "gic_erp.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "gic_erp.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["gic_erp.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"gic_erp.tasks.all"
# 	],
# 	"daily": [
# 		"gic_erp.tasks.daily"
# 	],
# 	"hourly": [
# 		"gic_erp.tasks.hourly"
# 	],
# 	"weekly": [
# 		"gic_erp.tasks.weekly"
# 	],
# 	"monthly": [
# 		"gic_erp.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "gic_erp.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "gic_erp.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "gic_erp.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["gic_erp.utils.before_request"]
# after_request = ["gic_erp.utils.after_request"]

# Job Events
# ----------
# before_job = ["gic_erp.utils.before_job"]
# after_job = ["gic_erp.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"gic_erp.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# ---------------------------------------------------------------------------
# GIC-ERP configuration
# ---------------------------------------------------------------------------

required_apps = ["erpnext"]

# Roles, local units (Mann, Bori, Petti...) and form decluttering.
after_install = "gic_erp.install.after_install"

# Frappe re-syncs standard workspaces on migrate, which can un-hide them.
# Re-apply the Industry Profile's screen visibility after every migrate.
after_migrate = ["gic_erp.setup.module_visibility.after_migrate"]

# Foundry burning loss on Stock Entry (Milestone 3).
doc_events = {
	"Stock Entry": {
		"before_validate": "gic_erp.manufacturing.foundry.apply_melt_to_stock",
		"validate": "gic_erp.manufacturing.foundry.validate_burning_loss",
	},
	# Kacha / Pakka billing and WhatsApp bill messages (Milestone 4).
	"Sales Invoice": {
		"before_insert": "gic_erp.billing.kacha_pakka.before_insert",
		"before_validate": "gic_erp.billing.kacha_pakka.before_validate",
		"validate": "gic_erp.billing.kacha_pakka.validate",
		"before_submit": "gic_erp.billing.kacha_pakka.before_submit",
		# FBR Digital Invoicing (Milestone 5), then the WhatsApp bill message.
		"on_submit": [
			"gic_erp.services.fbr_sync.on_sales_invoice_submit",
			"gic_erp.services.whatsapp.on_sales_invoice_submit",
		],
	},
	"Payment Entry": {
		"on_submit": "gic_erp.services.whatsapp.on_payment_entry_submit",
	},
}

doctype_js = {"Sales Invoice": "public/js/sales_invoice.js"}

# Blank CI sites: finish ERPNext's setup wizard before the test suite runs.
before_tests = "gic_erp.tests.utils.before_tests"

# Exported with `bench --site <site> export-fixtures --app gic_erp`.
# Only records owned by GIC: module "GIC ERP" or a "GIC " name prefix.
# The "GIC Standard User" Module Profile is NOT a fixture: it is computed per site
# from the GIC Industry Profile, so shipping one site's copy would be wrong.
# GIC workspaces are standard workspaces in gic_erp/gic_erp/workspace/ (synced on
# migrate), not fixtures, so they are not listed here.
# GIC role permissions (Custom DocPerm) are NOT fixtures either: see setup/permissions.py.
fixtures = [
	{"dt": "Custom Field", "filters": [["module", "=", "GIC ERP"]]},
	{"dt": "Property Setter", "filters": [["module", "=", "GIC ERP"]]},
	{"dt": "Role", "filters": [["name", "like", "GIC %"]]},
]

# GICNEXT branding. gic_erp is installed after ERPNext, so these override ERPNext's
# logo, favicon and splash. Name, help menu, email footer and letterhead are set in
# setup/branding.py (on install, by patch, and after every migrate).
app_logo_url = "/assets/gic_erp/images/gicnext-logo.png"
app_include_css = "gicnext.bundle.css"
web_include_css = "gicnext_web.bundle.css"
website_context = {
	"favicon": "/assets/gic_erp/images/gicnext-favicon.png",
	"splash_image": "/assets/gic_erp/images/gicnext-splash.png",
}
email_brand_image = "assets/gic_erp/images/gicnext-logo.png"
