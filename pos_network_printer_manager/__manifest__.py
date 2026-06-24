# -*- coding: utf-8 -*-
{
    "name": "POS Network Printer Manager",
    "version": "18.0.1.0.0",
    "category": "Sales/Point of Sale",
    "summary": "Manage multiple kitchen/bar network (ePOS / IoT) order printers for "
               "cloud-hosted Odoo 18 Point of Sale, with print-job logging, "
               "automatic retry and a same-LAN reachability diagnostic tool.",
    "description": """
POS Network Printer Manager
===========================

A production-oriented layer on top of Odoo 18's native Point of Sale order
printing (``pos.printer`` / ``pos_epson_printer``), designed for the common
situation where Odoo is hosted online (cloud / SaaS) but the kitchen and bar
receipt printers only exist on the restaurant's **local network** and have no
public IP address.

It does not replace the native printing pipeline (which already prints from the
cashier's browser straight to the printer's LAN IP); it makes that pipeline
**manageable, observable and supportable** for an integrator:

* Group printers into named **stations** (Kitchen, Bar, Cold, Grill, Pizza...).
* **Archive / activate** printers without losing their configuration.
* **Log every print job** (success or failure) into a backend audit model so
  support staff can see, from the cloud, when a station stopped printing.
* **Automatic retry** of a failed print, with a configurable number of attempts
  and delay, set per Point of Sale.
* A standalone, same-LAN **reachability diagnostic page** that the on-site staff
  open in a browser on the restaurant network to test every configured printer
  IP without touching the POS session.

See the ``docs/`` folder for the full architecture explanation and the answer to
"does Odoo 18 have a built-in solution for cloud + local-network printers?".
    """,
    "author": "Custom Odoo Integration",
    "website": "https://www.odoo.com/documentation/18.0/applications/sales/point_of_sale.html",
    "license": "LGPL-3",
    "depends": [
        "point_of_sale",
        "pos_restaurant",
        "pos_epson_printer",
    ],
    "data": [
        "security/printer_security.xml",
        "security/ir.model.access.csv",
        "views/pos_printer_views.xml",
        "views/pos_printer_job_views.xml",
        "views/res_config_settings_views.xml",
        "views/diagnostics_templates.xml",
        "views/pos_printer_menus.xml",
    ],
    "demo": [
        "demo/pos_printer_demo.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_network_printer_manager/static/src/app/printer/printer_runtime.js",
            "pos_network_printer_manager/static/src/app/printer/printer_log.js",
            "pos_network_printer_manager/static/src/app/printer/base_printer_patch.js",
            "pos_network_printer_manager/static/src/app/printer/pos_store_patch.js",
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
