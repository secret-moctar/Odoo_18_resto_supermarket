/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/store/pos_store";
import { printerRuntime } from "./printer_runtime";

/**
 * Copy the relevant `pos.config` settings into the printer runtime singleton
 * once the POS data has been processed, so the low-level BasePrinter patch can
 * apply the configured retry / logging policy.
 */
patch(PosStore.prototype, {
    async afterProcessServerData() {
        await super.afterProcessServerData(...arguments);
        const config = this.config || {};
        printerRuntime.logJobs =
            config.npm_log_jobs !== undefined ? !!config.npm_log_jobs : true;
        printerRuntime.logSuccess = !!config.npm_log_success;
        printerRuntime.maxAttempts = Math.max(
            1, parseInt(config.npm_max_print_attempts, 10) || 1
        );
        printerRuntime.retryDelayMs = Math.max(
            0, parseInt(config.npm_retry_delay, 10) || 0
        );
        printerRuntime.configId = config.id || false;
        printerRuntime.sessionId = (this.session && this.session.id) || false;
    },
});
