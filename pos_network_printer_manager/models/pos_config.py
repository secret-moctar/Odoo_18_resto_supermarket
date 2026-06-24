# -*- coding: utf-8 -*-
from odoo import api, fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    npm_log_jobs = fields.Boolean(
        string="Log Printer Jobs",
        default=True,
        help="Record every order-printer attempt (success or failure) in the "
             "Print Jobs log so support can monitor printer health remotely.")

    npm_log_success = fields.Boolean(
        string="Also Log Successful Jobs",
        default=False,
        help="When enabled, successful prints are logged too (larger log, full "
             "audit trail). When disabled, only failures are stored.")

    npm_max_print_attempts = fields.Integer(
        string="Print Attempts",
        default=2,
        help="How many times the browser will try to reach a printer before "
             "giving up on a single ticket. 1 disables automatic retry.")

    npm_retry_delay = fields.Integer(
        string="Retry Delay (ms)",
        default=1500,
        help="Pause in milliseconds between two print attempts of the same "
             "ticket.")

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields_list = super()._load_pos_data_fields(config_id)
        for extra in (
            "npm_log_jobs",
            "npm_log_success",
            "npm_max_print_attempts",
            "npm_retry_delay",
        ):
            if extra not in fields_list:
                fields_list.append(extra)
        return fields_list
