/** @odoo-module */

/**
 * Mutable runtime configuration for the printer enhancements.
 *
 * Populated once per POS session from the active `pos.config` (see
 * `pos_store_patch.js`) and read by the BasePrinter patch. Kept as a module
 * singleton so the low-level printer patch can reach it without a reference to
 * the POS store.
 */
export const printerRuntime = {
    logJobs: true,
    logSuccess: false,
    maxAttempts: 2,
    retryDelayMs: 1500,
    logEndpoint: "/pos_network_printer/log",
    // Set from the store so logged jobs can be tied back to a POS / session.
    configId: false,
    sessionId: false,
};
