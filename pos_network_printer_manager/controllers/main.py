# -*- coding: utf-8 -*-
import logging

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class PosNetworkPrinterController(http.Controller):
    """HTTP endpoints used by the POS frontend and the diagnostic page.

    All routes require an authenticated user (``auth="user"``).  Printing and
    diagnostics are performed by the *browser*, not the server, so these routes
    only ever record outcomes or hand configuration data to the client; they
    never reach out to a printer themselves (the server cannot — the printers
    live on the restaurant LAN, behind NAT).
    """

    # ------------------------------------------------------------------
    # Print-job ingestion (called by the POS, best-effort, non-blocking)
    # ------------------------------------------------------------------
    @http.route("/pos_network_printer/log", type="json", auth="user")
    def log_printer_job(self, **payload):
        try:
            job_id = request.env["pos.printer.job"].log_from_frontend(payload)
            return {"ok": True, "job_id": job_id}
        except Exception:  # pragma: no cover - must never break the POS
            _logger.exception("Unable to log POS printer job")
            return {"ok": False}

    # ------------------------------------------------------------------
    # Configuration feed for the standalone diagnostic page
    # ------------------------------------------------------------------
    @http.route("/pos_network_printer/printers", type="json", auth="user")
    def list_printers(self, config_id=None):
        """Return the configured order printers as plain JSON.

        Restricted to POS users.  Only the data needed to probe a printer from
        the browser is exposed (id, label, IP, protocol hint).
        """
        if not request.env.user.has_group("point_of_sale.group_pos_user"):
            return {"printers": []}

        domain = [("active", "=", True)]
        printers = request.env["pos.printer"].sudo().search(
            domain, order="sequence, name")

        result = []
        for printer in printers:
            is_epson = printer.printer_type == "epson_epos"
            ip = printer.epson_printer_ip if is_epson else printer.proxy_ip
            if not ip or ip == "0.0.0.0":
                continue
            result.append({
                "id": printer.id,
                "name": printer.name,
                "station_type": printer.station_type or "",
                "location_note": printer.location_note or "",
                "printer_type": printer.printer_type,
                "is_epson": is_epson,
                "ip": ip,
            })
        return {"printers": result}

    # ------------------------------------------------------------------
    # Standalone, same-LAN reachability diagnostic page
    # ------------------------------------------------------------------
    @http.route("/pos_network_printer/diagnostics", type="http",
                auth="user", website=False)
    def diagnostics_page(self, **kw):
        """Render a self-contained page run from a browser on the LAN.

        The integrator / on-site staff opens this URL on a device that sits on
        the same network as the printers.  The page then probes each configured
        printer IP directly from that browser — exactly mirroring how the POS
        reaches the printers — and reports which stations are reachable.
        """
        if not request.env.user.has_group("point_of_sale.group_pos_user"):
            return request.not_found()
        return request.render(
            "pos_network_printer_manager.diagnostics_page", {})
