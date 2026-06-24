/*
 * Standalone diagnostics page logic (plain ES5-ish, no bundler).
 *
 * Loaded by the QWeb template `pos_network_printer_manager.diagnostics_page`
 * and executed in a browser that sits on the restaurant's local network.
 * It asks the Odoo server for the list of configured printers, then probes
 * each printer IP *directly from this browser* — the same path the POS uses.
 */
(function () {
    "use strict";

    var PROBE_TIMEOUT_MS = 4000;

    // Minimal JSON-RPC call to an Odoo `type="json"` controller route.
    function jsonRpc(url, params) {
        return fetch(url, {
            method: "POST",
            credentials: "same-origin",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                jsonrpc: "2.0",
                method: "call",
                params: params || {},
            }),
        })
            .then(function (resp) { return resp.json(); })
            .then(function (data) {
                if (data.error) {
                    throw new Error(data.error.message || "RPC error");
                }
                return data.result;
            });
    }

    // Probe a single printer. We use `no-cors` so that a genuine HTTP response
    // from the printer resolves (even without CORS headers), while an
    // unreachable host / blocked mixed-content request rejects.
    function probePrinter(printer) {
        var protocol = printer.is_epson ? "https:" : "http:";
        var url = protocol + "//" + printer.ip +
            "/cgi-bin/epos/service.cgi?devid=local_printer&timeout=" + PROBE_TIMEOUT_MS;

        var controller = new AbortController();
        var timer = setTimeout(function () { controller.abort(); }, PROBE_TIMEOUT_MS);

        return fetch(url, {
            method: "POST",
            mode: "no-cors",
            signal: controller.signal,
            headers: { "Content-Type": "text/xml; charset=utf-8" },
            // An empty ePOS envelope; the printer only needs to answer the TCP
            // request for the reachability test to succeed.
            body:
                '<?xml version="1.0" encoding="utf-8"?>' +
                '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/">' +
                "<s:Body><epos-print xmlns=\"http://www.epson-pos.com/schemas/2011/03/epos-print\"/>" +
                "</s:Body></s:Envelope>",
        })
            .then(function () { return { reachable: true }; })
            .catch(function (err) {
                return { reachable: false, error: String(err && err.message || err) };
            })
            .then(function (res) { clearTimeout(timer); return res; });
    }

    function el(tag, attrs, children) {
        var node = document.createElement(tag);
        attrs = attrs || {};
        Object.keys(attrs).forEach(function (k) {
            if (k === "class") { node.className = attrs[k]; }
            else if (k === "text") { node.textContent = attrs[k]; }
            else { node.setAttribute(k, attrs[k]); }
        });
        (children || []).forEach(function (c) { node.appendChild(c); });
        return node;
    }

    function setStatus(cell, state, label) {
        cell.innerHTML = "";
        cell.appendChild(el("span", { class: "pill " + state, text: label }));
    }

    function render(printers) {
        var tbody = document.getElementById("printer-rows");
        tbody.innerHTML = "";

        if (!printers.length) {
            tbody.appendChild(
                el("tr", {}, [
                    el("td", {
                        colspan: "6", class: "muted",
                        text: "No printers configured with a usable IP address.",
                    }),
                ])
            );
            return [];
        }

        return printers.map(function (printer) {
            var statusCell = el("td", {});
            setStatus(statusCell, "unknown", "Not tested");

            var actionsCell = el("td", {});
            var testBtn = el("button", { text: "Test" });
            actionsCell.appendChild(testBtn);

            if (printer.is_epson) {
                var openLink = el("a", {
                    href: "https://" + printer.ip + "/",
                    target: "_blank",
                    text: "Open printer page",
                });
                openLink.style.marginLeft = "8px";
                actionsCell.appendChild(openLink);
            }

            var row = el("tr", {}, [
                el("td", { text: printer.station_type || "—" }),
                el("td", { text: printer.name }),
                el("td", { text: printer.is_epson ? "Epson ePOS" : "IoT" }),
                el("td", {}, [el("code", { text: printer.ip })]),
                statusCell,
                actionsCell,
            ]);

            var entry = { printer: printer, statusCell: statusCell, testBtn: testBtn };
            testBtn.addEventListener("click", function () { runTest(entry); });
            document.getElementById("printer-rows").appendChild(row);
            return entry;
        });
    }

    function runTest(entry) {
        entry.testBtn.disabled = true;
        setStatus(entry.statusCell, "testing", "Testing…");
        return probePrinter(entry.printer).then(function (res) {
            if (res.reachable) {
                setStatus(entry.statusCell, "ok", "Reachable");
            } else {
                setStatus(entry.statusCell, "ko", "Unreachable");
                entry.statusCell.title = res.error || "";
            }
            entry.testBtn.disabled = false;
            return res;
        });
    }

    function load() {
        var tbody = document.getElementById("printer-rows");
        tbody.innerHTML =
            '<tr><td colspan="6" class="muted">Loading…</td></tr>';
        return jsonRpc("/pos_network_printer/printers", {})
            .then(function (result) {
                var entries = render((result && result.printers) || []);
                var ctx = document.getElementById("page-context");
                ctx.textContent = entries.length + " printer(s) loaded.";
                window.__npmEntries = entries;
            })
            .catch(function (err) {
                tbody.innerHTML = "";
                tbody.appendChild(
                    el("tr", {}, [
                        el("td", {
                            colspan: "6", class: "pill ko",
                            text: "Could not load printer list: " + err.message,
                        }),
                    ])
                );
            });
    }

    function testAll() {
        var entries = window.__npmEntries || [];
        var btn = document.getElementById("btn-test-all");
        btn.disabled = true;
        Promise.all(entries.map(runTest)).then(function () {
            btn.disabled = false;
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        document.getElementById("btn-reload").addEventListener("click", load);
        document.getElementById("btn-test-all").addEventListener("click", testAll);
        load();
    });
})();
