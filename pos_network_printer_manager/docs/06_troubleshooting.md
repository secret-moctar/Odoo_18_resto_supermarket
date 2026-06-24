# 6. Troubleshooting

Work top to bottom: the most common causes are first.

## 6.1 Nothing prints at the kitchen / bar at all

| Check | How |
|---|---|
| Order printers enabled? | Settings → Point of Sale → Restaurant & Bar → **Kitchen Printers** on, and the printers listed on the POS. |
| Printer attached to *this* POS? | The `printer_ids` of the POS config must include the printer. |
| Items have a routed category? | Each product needs a POS Category that is in the printer's **Printed Product Categories**. Unrouted items print nowhere. |
| Mixed content / certificate? | Cloud Odoo is HTTPS. See [`05_https_certificates.md`](05_https_certificates.md). This is the most common cloud cause. |
| Printer reachable? | Run **Printer Diagnostics** from a POS device. |

## 6.2 Diagnostics page says "Unreachable"

Likely causes, in order:

1. **Certificate not accepted** (Epson, HTTPS) — click **Open printer page**,
   accept the certificate, re-test. See [`05`](05_https_certificates.md).
2. **Wrong / changed IP** — the printer got a new DHCP address. Set a DHCP
   reservation or static IP. See [`04`](04_cloud_lan_networking.md) §4.2.
3. **Different subnet / VLAN / firewall** — the POS device can't route to the
   printer. Allow POS → printer on TCP 80/443 (and 8043 on some models).
4. **Printer off / asleep / out of paper** — check the device.
5. **Wi-Fi drop** — prefer Ethernet.

> Note: the diagnostics probe is a best-effort reachability test from the
> browser. A "Reachable" result means a connection opened; it does not by itself
> prove a ticket will render, but "Unreachable" almost always points to one of
> the issues above.

## 6.3 Some stations print, others don't

- The failing printer's IP/cert/network — re-check just that one in diagnostics.
- **Category routing**: the items for that station aren't in that printer's
  Printed Product Categories. Fix the category assignment.

## 6.4 Items print at the wrong station

Two printers share a category, or a product is in the wrong POS category. Review
**Printed Product Categories** on each printer and the product's POS category so
each category maps to exactly the intended printer(s).

## 6.5 Tickets occasionally missing

- Set **Print Attempts** to ≥ 2 and a **Retry Delay** (Settings → Network
  Printer Manager) so transient blips are retried.
- Turn on **Log Printer Jobs** (and optionally **Also Log Successes**) and check
  **Configuration → Printer Jobs** filtered on *Failures* to see the pattern
  (which station, which times, what error).
- Move the printer from Wi-Fi to Ethernet if failures cluster on one device.

## 6.6 "It worked on the on-premise demo but not on the cloud instance"

This is almost always **mixed content / HTTPS** (§6.1, [`05`](05_https_certificates.md)).
On-premise Odoo is often served over HTTP, so the browser allowed the plain-HTTP
request to the printer. The cloud instance is HTTPS, so the same request is now
blocked until the printer is reached over HTTPS with a trusted certificate.

## 6.7 The Printer Jobs log stays empty

- **Log Printer Jobs** may be off for that POS, or **Also Log Successes** is off
  and nothing has failed yet (by default only failures are logged).
- Logging is best-effort and non-blocking: if the POS is offline at the moment
  of printing, that job may not reach the server. This never blocks printing.

## 6.8 Where to look in the code

| Symptom area | File |
|---|---|
| Retry / logging behaviour | `static/src/app/printer/base_printer_patch.js` |
| Runtime settings not applied | `static/src/app/printer/pos_store_patch.js`, `models/pos_config.py` |
| Log endpoint | `controllers/main.py` → `/pos_network_printer/log`, `models/pos_printer_job.py` |
| Diagnostics page | `controllers/main.py`, `views/diagnostics_templates.xml`, `static/src/diagnostics/diagnostics.js` |
