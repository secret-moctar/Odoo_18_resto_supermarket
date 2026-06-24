/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { BasePrinter } from "@point_of_sale/app/printer/base_printer";
import { printerRuntime } from "./printer_runtime";
import { logPrinterJob } from "./printer_log";

function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
}

/**
 * Wrap the native `printReceipt` to add:
 *   1. configurable automatic retry when a print attempt fails, and
 *   2. best-effort logging of the final outcome to the backend audit model.
 *
 * Both behaviours are purely additive: the original result object is always
 * returned unchanged to the caller, so the rest of the POS keeps working
 * exactly as before even if this layer misbehaves.
 */
patch(BasePrinter.prototype, {
    async printReceipt(receipt) {
        const maxAttempts = Math.max(1, printerRuntime.maxAttempts || 1);
        let result = { successful: false };
        let attempt = 0;

        while (attempt < maxAttempts) {
            attempt += 1;
            result = await super.printReceipt(...arguments);
            if (result && result.successful) {
                break;
            }
            if (attempt < maxAttempts && printerRuntime.retryDelayMs > 0) {
                await sleep(printerRuntime.retryDelayMs);
            }
        }

        this._npmLogOutcome(result, attempt);
        return result;
    },

    _npmLogOutcome(result, attempt) {
        const successful = !!(result && result.successful);
        if (!printerRuntime.logJobs) {
            return;
        }
        // When success logging is off, only persist failures.
        if (successful && !printerRuntime.logSuccess) {
            return;
        }
        logPrinterJob({
            printer_name: this.name || this.printerName || "",
            printer_ip: this.ip || this.address || "",
            printer_type: this.constructor?.name || "",
            successful,
            attempts: attempt,
            error: successful
                ? ""
                : (result?.message?.body || result?.message?.title || "Unknown error"),
        });
    },
});
