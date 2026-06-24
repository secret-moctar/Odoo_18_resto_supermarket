# POS Network Printer Manager (Odoo 18)

Manage **multiple kitchen / bar network printers** for a restaurant running
Odoo 18 Point of Sale — specifically for the case where **Odoo is hosted online
(cloud / SaaS)** but the printers live only on the **restaurant's local
network** and have **no public IP address**.

---

## TL;DR — Does Odoo 18 solve "cloud Odoo + LAN-only printers" out of the box?

**Yes.** And understanding *why* is the key to this whole module.

In Odoo 18 POS, **the print job does not travel through the Odoo server.** The
POS interface runs in the **cashier's browser** (on a tablet / PC inside the
restaurant). When an order is sent to the kitchen, *that browser* opens a direct
network connection to the printer's **local IP address** and pushes the ticket
to it.

```
   Cloud (public internet)                 Restaurant LAN (private, no public IP)
 ┌────────────────────────┐              ┌───────────────────────────────────────┐
 │  Odoo 18 server (SaaS) │   HTTPS      │  Cashier browser ──LAN──> Kitchen IP   │
 │  - loads POS app       │ <══════════> │  (tablet/PC)     ──LAN──> Bar IP       │
 │  - stores orders       │   page/data  │                  ──LAN──> Dessert IP   │
 └────────────────────────┘              └───────────────────────────────────────┘
        the server NEVER talks to the printers ───────────────^
```

Because the browser and the printers are on the **same LAN**, the printers do
**not** need a public IP. The cloud server only ever serves the POS web app and
stores the orders; it never reaches the printers.

There are **two built-in mechanisms** that make this work:

1. **Epson ePOS printers (no extra hardware).** Epson TM printers with built-in
   Ethernet/Wi-Fi and the ePOS protocol are driven *directly from the browser*.
   You configure them by IP under *Point of Sale → Orders → Preparation
   Printers* (or *Settings → Restaurant & Bar → Kitchen Printers*). **This is the
   recommended approach for cloud-hosted Odoo.**
2. **IoT Box.** A small device (or virtual IoT box) placed on the LAN that
   bridges generic USB / network ESC-POS printers to Odoo. Use this when your
   printers are *not* ePOS-capable.

The **one real catch** is HTTPS / "mixed content": a cloud Odoo page is served
over **HTTPS**, and browsers refuse to let an HTTPS page talk to a plain-HTTP
device. So the ePOS printer must be reached over **HTTPS**, which means its
self-signed certificate has to be trusted in the browser once. See
[`docs/05_https_certificates.md`](docs/05_https_certificates.md).

This module **does not replace** that native pipeline — it makes it
**manageable, observable, and supportable** for a hosting integrator.

---

## What this module adds

| Feature | Why it matters for a cloud integrator |
|---|---|
| **Station metadata** on each printer (Kitchen / Bar / Grill / Pizza / Dessert…), physical location, network notes | Operate a fleet of printers across many restaurants without guessing what each IP is |
| **Archive / activate** printers | Take a broken printer out of service without deleting its config |
| **Print-job audit log** (`pos.printer.job`) | The server normally can't see whether a kitchen ticket printed — now every attempt (and every failure) is recorded and queryable from the cloud |
| **Automatic retry** (configurable attempts + delay, per POS) | A transient Wi-Fi blip no longer silently loses a kitchen ticket |
| **Same-LAN diagnostic page** (`/pos_network_printer/diagnostics`) | On-site staff open one URL on the restaurant network and test every configured printer IP in seconds |
| **Job health on the printer form** (job count, failure count, last result) | Spot the failing station at a glance |

> It does **not** route order lines itself — Odoo's native *Printed Product
> Categories* on each printer already decide what prints where. This module
> layers operations, monitoring and diagnostics on top of that.

---

## Requirements

- Odoo **18.0**
- Depends on: `point_of_sale`, `pos_restaurant`, `pos_epson_printer` (all
  standard Odoo addons)
- Epson ePOS-capable printers (recommended) **or** an IoT Box for generic
  ESC-POS printers

## Installation

```bash
# 1. Drop the module in your addons path
cp -r pos_network_printer_manager /path/to/odoo/addons/

# 2. Update the app list and install
#    Apps → Update Apps List → search "Network Printer Manager" → Install
```

Then configure as described in [`docs/03_printer_setup.md`](docs/03_printer_setup.md).

## Documentation

The `docs/` folder contains the full story:

1. [`01_architecture.md`](docs/01_architecture.md) — how Odoo 18 POS printing
   really works, and why cloud + LAN printers is *not* a problem
2. [`02_installation.md`](docs/02_installation.md) — install & upgrade
3. [`03_printer_setup.md`](docs/03_printer_setup.md) — configure printers,
   stations and category routing
4. [`04_cloud_lan_networking.md`](docs/04_cloud_lan_networking.md) — network
   design, static IPs, VLANs, the "no public IP" question answered in depth
5. [`05_https_certificates.md`](docs/05_https_certificates.md) — the
   mixed-content / self-signed certificate issue and how to fix it
6. [`06_troubleshooting.md`](docs/06_troubleshooting.md) — symptom → cause → fix
7. [`07_faq.md`](docs/07_faq.md) — IoT box vs ePOS, multiple restaurants, etc.

## License

LGPL-3
