# 3. Setting up printers, stations and routing

This walks through a realistic restaurant setup: a **kitchen** printer, a
**bar** printer, and a **dessert** printer, each printing only the items that
belong to it.

## 3.1 Put the printers on the network

1. Connect each printer to the LAN (Ethernet strongly recommended over Wi-Fi for
   reliability).
2. Give each printer a **static IP** — either configured on the printer, or a
   **DHCP reservation** on the router keyed to the printer's MAC address. A
   printer whose IP changes will silently stop printing. See
   [`04_cloud_lan_networking.md`](04_cloud_lan_networking.md).
3. Most Epson printers print a **status sheet** with their current IP when
   powered on or when the feed button is held — use it to read the IP.

## 3.2 Enable order printers on the POS

**Settings → Point of Sale**, pick your POS, then under **Restaurant & Bar**
enable **Kitchen Printers** (this sets `is_order_printer`). You can create
printers right there, or manage them under **Point of Sale → Orders →
Preparation Printers**.

## 3.3 Create each printer

For an **Epson ePOS** printer (recommended for cloud Odoo):

| Field | Value |
|---|---|
| Name | `Kitchen` |
| Printer Type | **Use an Epson printer** |
| Epson Printer IP Address | `192.168.1.51` |
| Printed Product Categories | the categories that should print here |
| **Station** (this module) | `Kitchen` |
| **Physical Location** (this module) | `Main kitchen pass` |
| **Network Notes** (this module) | `DHCP reservation, switch port 7` |

For an **IoT** printer: choose **Use an IoT system** and set the **Proxy IP** to
the IoT box address; the printer must be connected to that box.

Repeat for `Bar` (`192.168.1.52`) and `Dessert Station` (`192.168.1.53`).

## 3.4 Route items to the right printer (the important part)

Routing is entirely driven by **Printed Product Categories** on each printer:

- **Kitchen** printer → categories *Starters, Mains, Sides*
- **Bar** printer → categories *Soft Drinks, Cocktails, Wine, Beer*
- **Dessert Station** printer → category *Desserts*

When an order is sent, Odoo looks at each printer's categories and prints, on
that printer, only the new/changed order lines whose product category matches.
A single order is therefore split across stations automatically.

> **Tip:** make sure every sellable product has a **POS Category** that is
> assigned to exactly one printer. A product whose category isn't assigned to
> any printer won't print anywhere; a category assigned to two printers prints
> in both places.

## 3.5 Attach the printers to the POS

On the POS config (**Settings → Point of Sale → Restaurant & Bar → Kitchen
Printers**, or the POS form's `printer_ids`), make sure all three printers are
listed for that Point of Sale.

## 3.6 Configure logging & retry (this module)

In **Settings → Point of Sale → Network Printer Manager**:

- **Log Printer Jobs** — keep on to record outcomes (recommended).
- **Also Log Successes** — on = full audit trail; off = only failures (smaller
  log). Default off.
- **Print Attempts** — e.g. `2` so a transient failure is retried once.
- **Retry Delay (ms)** — e.g. `1500`.

## 3.7 Test before going live

Open **Point of Sale → Configuration → Printer Diagnostics** **from a device on
the restaurant LAN** and click **Test all printers**. Every station should show
**Reachable**. If not, see [`06_troubleshooting.md`](06_troubleshooting.md).

Then, in a real POS session, send a test order containing one item per station
and confirm each ticket prints at the correct printer.
