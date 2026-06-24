# -*- coding: utf-8 -*-
from odoo import _, api, fields, models


class PosPrinter(models.Model):
    """Extend the native order printer with management metadata.

    Odoo's ``pos.printer`` already carries everything needed to *print*
    (``printer_type``, ``proxy_ip`` for IoT, ``epson_printer_ip`` for Epson
    ePOS, and ``product_categories_ids`` to decide what is routed to the
    printer).  This layer adds the bookkeeping an integrator needs to *operate*
    a fleet of printers across one or several restaurants.
    """

    _inherit = "pos.printer"

    # ``active`` turns the printer into an archivable record.  A printer that is
    # temporarily broken can be archived (and removed from the running POS via
    # the config) without deleting its configuration.
    active = fields.Boolean(default=True)

    sequence = fields.Integer(
        default=10,
        help="Display order of the printer in lists and on the diagnostic page.",
    )

    station_type = fields.Selection(
        selection=[
            ("kitchen", "Kitchen"),
            ("bar", "Bar"),
            ("cold", "Cold / Pantry"),
            ("hot", "Hot Line"),
            ("grill", "Grill"),
            ("pizza", "Pizza Oven"),
            ("dessert", "Dessert / Pastry"),
            ("counter", "Counter / Pickup"),
            ("other", "Other"),
        ],
        default="kitchen",
        string="Station",
        help="Semantic label for the preparation point this printer serves. "
             "Purely informative; the actual routing is driven by the "
             "Printed Product Categories.",
    )

    location_note = fields.Char(
        string="Physical Location",
        help="Free text describing where the printer physically sits "
             "(e.g. 'Main kitchen pass', 'Bar back wall').",
    )

    network_hint = fields.Char(
        string="Network Notes",
        help="Optional reminder for support: VLAN, switch port, MAC address, "
             "static-DHCP reservation, etc.",
    )

    # ------------------------------------------------------------------
    # Print-job statistics, fed by the audit log (pos.printer.job).
    # ------------------------------------------------------------------
    job_count = fields.Integer(
        string="Logged Jobs", compute="_compute_job_stats")
    job_failed_count = fields.Integer(
        string="Failed Jobs", compute="_compute_job_stats")
    last_job_date = fields.Datetime(
        string="Last Print", compute="_compute_job_stats")
    last_job_state = fields.Selection(
        selection=[("success", "Success"), ("failed", "Failed")],
        string="Last Result", compute="_compute_job_stats")

    def _compute_job_stats(self):
        Job = self.env["pos.printer.job"]
        # Only saved records have rows in the log; skip NewId / unsaved records.
        saved = self.filtered(lambda p: isinstance(p.id, int))
        for printer in self - saved:
            printer.job_count = 0
            printer.job_failed_count = 0
            printer.last_job_date = False
            printer.last_job_state = False
        if not saved:
            return
        # Aggregate in one read_group rather than per-record queries.
        grouped = Job.read_group(
            domain=[("printer_id", "in", saved.ids)],
            fields=["printer_id", "state"],
            groupby=["printer_id", "state"],
            lazy=False,
        )
        totals = {}
        failed = {}
        for row in grouped:
            pid = row["printer_id"][0]
            count = row["__count"]
            totals[pid] = totals.get(pid, 0) + count
            if row.get("state") == "failed":
                failed[pid] = failed.get(pid, 0) + count
        for printer in saved:
            printer.job_count = totals.get(printer.id, 0)
            printer.job_failed_count = failed.get(printer.id, 0)
            last = Job.search(
                [("printer_id", "=", printer.id)],
                order="create_date desc", limit=1)
            printer.last_job_date = last.create_date if last else False
            printer.last_job_state = last.state if last else False

    @api.model
    def _load_pos_data_fields(self, config_id):
        # Make the management fields available to the POS frontend so the
        # diagnostic and routing logic can read them client-side.
        fields_list = super()._load_pos_data_fields(config_id)
        for extra in ("station_type", "sequence", "location_note"):
            if extra not in fields_list:
                fields_list.append(extra)
        return fields_list

    def action_view_jobs(self):
        """Open the print-job log filtered on this printer."""
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Print Jobs"),
            "res_model": "pos.printer.job",
            "view_mode": "list,form",
            "domain": [("printer_id", "=", self.id)],
            "context": {"default_printer_id": self.id, "search_default_group_state": 1},
        }
