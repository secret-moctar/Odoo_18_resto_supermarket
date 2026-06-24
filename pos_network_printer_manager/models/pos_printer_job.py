# -*- coding: utf-8 -*-
import logging

from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class PosPrinterJob(models.Model):
    """Audit trail of every print attempt sent from a POS browser session.

    Because printing happens *in the cashier's browser* (the browser POSTs the
    ePOS payload straight to the printer's LAN IP), the Odoo server normally has
    no idea whether a kitchen ticket actually came out.  The POS frontend reports
    the outcome of each attempt back to this model through a lightweight HTTP
    controller, giving an integrator a server-side, queryable view of printer
    health across every restaurant they host.
    """

    _name = "pos.printer.job"
    _description = "POS Printer Job Log"
    _order = "create_date desc"
    _rec_name = "display_reference"

    printer_id = fields.Many2one(
        "pos.printer", string="Printer", ondelete="set null", index=True,
        help="Resolved server-side by matching the reported name / IP against "
             "the configured printers.")
    printer_name = fields.Char(string="Reported Printer Name")
    printer_ip = fields.Char(string="Reported IP / Host")
    printer_type = fields.Char(string="Reported Type")
    station_type = fields.Selection(
        related="printer_id.station_type", string="Station", store=True)

    config_id = fields.Many2one("pos.config", string="Point of Sale", index=True)
    session_id = fields.Many2one("pos.session", string="POS Session", index=True)
    pos_reference = fields.Char(string="Order Reference")

    state = fields.Selection(
        selection=[("success", "Success"), ("failed", "Failed")],
        string="Result", required=True, default="failed", index=True)
    attempts = fields.Integer(string="Attempts", default=1)
    error_message = fields.Text(string="Error Detail")

    client_timestamp = fields.Char(
        string="Client Timestamp",
        help="ISO timestamp as reported by the browser that produced the job.")

    company_id = fields.Many2one(
        "res.company", string="Company",
        default=lambda self: self.env.company, index=True)

    display_reference = fields.Char(
        string="Reference", compute="_compute_display_reference")

    @api.depends("printer_name", "printer_ip", "create_date", "state")
    def _compute_display_reference(self):
        for job in self:
            label = job.printer_name or job.printer_ip or "Printer"
            job.display_reference = "%s · %s" % (
                label, dict(self._fields["state"].selection).get(job.state, ""))

    # ------------------------------------------------------------------
    # Ingestion from the POS frontend
    # ------------------------------------------------------------------
    @api.model
    def log_from_frontend(self, payload):
        """Create a job record from a (trusted, authenticated) POS payload.

        ``payload`` is a plain dict coming from the browser.  Every field is
        treated as untrusted input and coerced defensively; a malformed payload
        must never raise, otherwise it could interfere with the printing flow on
        the client side.
        """
        payload = payload or {}
        successful = bool(payload.get("successful"))
        printer_ip = (payload.get("printer_ip") or "").strip()
        printer_name = (payload.get("printer_name") or "").strip()

        vals = {
            "printer_name": printer_name[:255],
            "printer_ip": printer_ip[:255],
            "printer_type": (payload.get("printer_type") or "")[:64],
            "pos_reference": (payload.get("pos_reference") or "")[:64],
            "client_timestamp": (payload.get("client_timestamp") or "")[:64],
            "state": "success" if successful else "failed",
            "attempts": _safe_int(payload.get("attempts"), default=1),
            "error_message": (payload.get("error") or "")[:2000] or False,
            "printer_id": self._resolve_printer(printer_ip, printer_name),
            "config_id": _safe_int(payload.get("config_id")) or False,
            "session_id": _safe_int(payload.get("session_id")) or False,
        }
        try:
            return self.sudo().create(vals).id
        except Exception:  # pragma: no cover - logging must never break printing
            _logger.exception("Failed to store POS printer job: %s", vals)
            return False

    @api.model
    def _resolve_printer(self, printer_ip, printer_name):
        """Best-effort match of the reported device to a pos.printer record."""
        Printer = self.env["pos.printer"].sudo()
        printer = Printer.browse()
        if printer_ip:
            printer = Printer.search(
                ["|", ("epson_printer_ip", "=", printer_ip),
                      ("proxy_ip", "=", printer_ip)], limit=1)
        if not printer and printer_name:
            printer = Printer.search([("name", "=", printer_name)], limit=1)
        return printer.id or False


def _safe_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
