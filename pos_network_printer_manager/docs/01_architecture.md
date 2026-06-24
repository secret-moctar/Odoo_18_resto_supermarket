# 1. Architecture — How Odoo 18 POS printing actually works

This is the most important document in the module. If you understand this, the
"cloud Odoo can't reach my LAN printers" worry disappears.

## 1.1 The key insight: printing happens in the browser

A common (wrong) mental model:

> "Odoo is in the cloud. The cloud server sends the order to the printer. The
> printer needs to be reachable from the cloud, so it needs a public IP."

That is **not** how Odoo 18 POS works for receipt / order printers.

The POS is a **web application that runs in the browser**. When a ticket needs
to be printed, the JavaScript running **in the cashier's browser** builds the
print payload and sends it **directly to the printer's IP address** over the
local network. The Odoo server is not involved in the actual print.

So the relevant network path is:

```
cashier's browser  ──────────────►  printer
   (on the LAN)        local LAN       (on the LAN)
```

not

```
cloud server  ─── ✗ never happens ✗ ───►  printer
```

Since the browser and the printer are on the **same local network**, the
printer only needs a **local IP** (e.g. `192.168.1.51`). It does **not** need a
public IP, port forwarding, or a VPN.

### Where this lives in the Odoo source

- `point_of_sale/static/src/app/printer/base_printer.js` — `BasePrinter`, the
  abstract printer with `printReceipt()`.
- `pos_epson_printer/static/src/app/epson_printer.js` — `EpsonPrinter` extends
  `BasePrinter` and POSTs the ePOS XML to
  `http(s)://<printer_ip>/cgi-bin/epos/service.cgi?devid=local_printer`. This
  `fetch` is issued **by the browser**.

This module patches `BasePrinter.printReceipt` (see
`static/src/app/printer/base_printer_patch.js`) to add retry + logging, without
changing the fundamental "browser → printer" path.

## 1.2 The data model

| Model | Role | Key fields |
|---|---|---|
| `pos.printer` | One order/preparation printer | `printer_type` (`iot` / `epson_epos`), `proxy_ip` (IoT box), `epson_printer_ip` (Epson), `product_categories_ids` (what to print) |
| `pos.config` | A Point of Sale | `is_order_printer`, `printer_ids` (the printers this POS uses) |
| `pos.category` | POS product category | assigned to printers to route items |

**Routing** = each `pos.printer` has `product_categories_ids`. When an order is
sent, the POS computes, per printer, which *new / changed* lines belong to that
printer's categories, and prints only those. That is how "starters go to the
cold station, mains to the hot line, drinks to the bar" works — purely by
category assignment. No code needed; it is configuration.

This module adds, on `pos.printer`: `station_type`, `location_note`,
`network_hint`, `active`, `sequence`, and computed job-health fields. It adds a
new model `pos.printer.job` for the audit log.

## 1.3 The two transports

### A. Epson ePOS (browser → printer, no extra hardware) — recommended for cloud

- Printer: Epson TM series with Ethernet/Wi-Fi + ePOS (e.g. TM-m30, TM-T88VI,
  TM-T20III Ethernet, TM-m30II…).
- `printer_type = epson_epos`, set `epson_printer_ip`.
- The browser POSTs ePOS-Print XML straight to the printer. Server uninvolved.
- **Best fit for cloud-hosted Odoo**, because nothing on the server side needs
  LAN access.

### B. IoT Box (browser/server → IoT box → printer)

- A physical Odoo IoT Box (or a self-hosted virtual IoT box) on the LAN.
- Generic USB / network ESC-POS printers plug into it.
- `printer_type = iot`, set `proxy_ip` to the IoT box address.
- Use when printers are **not** ePOS-capable.

> ⚠️ The IoT Box must be on the same LAN as the browser. For cloud Odoo, the
> browser talks to the IoT box over the LAN. This still avoids needing a public
> IP on the printers, but adds a piece of hardware to maintain.

## 1.4 The only real obstacle: HTTPS / mixed content

Cloud Odoo is served over **HTTPS**. Browsers enforce a rule: a page loaded over
HTTPS may not make requests to plain **HTTP** resources ("mixed content"). A
bare ePOS printer answers on HTTP by default, so the direct request is blocked.

The fix is to reach the printer over **HTTPS** too. ePOS printers ship a
**self-signed certificate**, which the browser distrusts until you accept it
once. This is the single most common reason "it doesn't print on our cloud
instance but worked on-premise".

Full walkthrough: [`05_https_certificates.md`](05_https_certificates.md).

## 1.5 What this module changes (and what it deliberately doesn't)

**Adds:**
- Operational metadata + archiving on printers.
- Per-print retry (configurable) at the `BasePrinter` level.
- Best-effort job logging to `pos.printer.job` via a JSON controller
  (`/pos_network_printer/log`).
- A standalone LAN diagnostic page (`/pos_network_printer/diagnostics`).

**Deliberately keeps native:**
- The actual print transport (ePOS / IoT).
- The category-based routing.
- The receipt rendering.

This keeps the module forward-compatible: Odoo can change *how* it prints and
this layer keeps working, because it only wraps the public extension points.
