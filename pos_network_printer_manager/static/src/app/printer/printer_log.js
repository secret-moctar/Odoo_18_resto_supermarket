/** @odoo-module */

import { rpc } from "@web/core/network/rpc";
import { printerRuntime } from "./printer_runtime";

/**
 * Best-effort, fire-and-forget logging of a print attempt.
 *
 * This must NEVER throw or block the printing flow: any failure (offline POS,
 * server hiccup) is swallowed and only logged to the console. The audit trail
 * is a support convenience, not part of the critical print path.
 *
 * @param {Object} payload outcome of a single ticket print
 */
export async function logPrinterJob(payload) {
    try {
        await rpc(printerRuntime.logEndpoint, {
            ...payload,
            config_id: printerRuntime.configId || false,
            session_id: printerRuntime.sessionId || false,
            client_timestamp: new Date().toISOString(),
        });
    } catch (error) {
        console.warn(
            "[pos_network_printer_manager] could not log printer job", error
        );
    }
}
