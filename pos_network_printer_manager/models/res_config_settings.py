# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # These mirror the pos.config fields and are edited from the POS settings
    # screen, scoped to the currently selected Point of Sale (pos_config_id).
    pos_npm_log_jobs = fields.Boolean(
        related="pos_config_id.npm_log_jobs", readonly=False)
    pos_npm_log_success = fields.Boolean(
        related="pos_config_id.npm_log_success", readonly=False)
    pos_npm_max_print_attempts = fields.Integer(
        related="pos_config_id.npm_max_print_attempts", readonly=False)
    pos_npm_retry_delay = fields.Integer(
        related="pos_config_id.npm_retry_delay", readonly=False)
