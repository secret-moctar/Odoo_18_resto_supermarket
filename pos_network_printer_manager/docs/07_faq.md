# 7. FAQ

### Does Odoo 18 have a built-in solution for cloud Odoo + LAN-only printers?

Yes. Odoo 18 POS prints **from the cashier's browser**, which is on the same LAN
as the printers, directly to each printer's local IP. The cloud server is never
in the print path, so the printers need **no public IP**. Two built-in
transports support this: **Epson ePOS** (browser → printer, no extra hardware,
recommended) and the **IoT Box** (for non-ePOS printers). The main gotcha is
HTTPS/mixed content — see [`05_https_certificates.md`](05_https_certificates.md).

### Then what does this module add, if Odoo already does it?

Manageability and observability for a hosting integrator: station metadata,
archiving, a **server-side audit log** of every print attempt (so you can see
from the cloud when a kitchen printer fails), **automatic retry**, and a
**same-LAN diagnostic page**. It does not change how printing or routing works.

### ePOS or IoT Box — which should I choose?

| | Epson ePOS | IoT Box |
|---|---|---|
| Extra hardware | None | Yes (a box per site) |
| Printer requirement | Epson TM with ePOS | Almost any USB/network ESC-POS |
| Cloud friendliness | Excellent (browser-direct) | Good, but extra device to maintain |
| Cert/mixed-content setup | Per device, once | Handled by the box |
| Recommended for | New cloud rollouts standardised on Epson | Mixed/legacy printer fleets |

For a greenfield cloud deployment, standardise on **Epson ePOS** and skip the
IoT Box.

### Do the printers need a public IP, port forwarding, or a VPN?

No, not for ePOS browser printing. Local IPs on the same subnet as the POS
device are enough. See [`04_cloud_lan_networking.md`](04_cloud_lan_networking.md).

### Can one order print to several printers at once?

Yes — that is the normal behaviour. Routing is by **Printed Product Categories**
on each printer. Starters go to the cold station, mains to the hot line, drinks
to the bar, all from a single order, automatically.

### Can I run this across many restaurants from one Odoo database?

Yes. Each restaurant is one or more `pos.config` records with their own
printers. The **Printer Jobs** log is filterable by Point of Sale and by station,
and is company-scoped in multi-company databases, so you can monitor every
site's printer health centrally.

### Does the retry feature risk double-printing?

Retry only triggers when an attempt **reports failure**. ePOS returns an
explicit success/failure, so a ticket that actually printed is not reprinted.
You control the attempt count and delay per POS; set attempts to `1` to disable
retry entirely.

### Is the diagnostics page safe to expose?

It requires an authenticated POS user (`point_of_sale.group_pos_user`) and only
returns printer labels/IPs to that user. It performs all probing **in the
browser** — the server never connects to a printer. It must be opened from a
device on the restaurant LAN to be meaningful.

### Why is my Printer Jobs log only showing failures?

By design: **Also Log Successes** is off by default to keep the log small. Turn
it on (Settings → Network Printer Manager) for a full audit trail.

### Does this work with Odoo Online (strict SaaS)?

The **native** ePOS printing works on Odoo Online. This **custom module**
requires **Odoo.sh** or self-hosting, because Odoo Online does not allow custom
modules. See [`02_installation.md`](02_installation.md) §2.2.

### Which Epson models are known to work?

Epson TM series with Ethernet/Wi-Fi and ePOS, e.g. TM-m30 / TM-m30II,
TM-T88VI/VII, TM-T20III (Ethernet), TM-T82III (Ethernet). Always confirm the
specific model lists "ePOS" / "ePOS-Print" support.
