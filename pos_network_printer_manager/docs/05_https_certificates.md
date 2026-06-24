# 5. HTTPS, mixed content & the ePOS self-signed certificate

This is the **#1 reason** ePOS printing "works on-premise but not on our cloud
instance". Read this before blaming the printer or the network.

## 5.1 The problem

- Your cloud Odoo is served over **HTTPS** (`https://yourcompany.odoo.com`).
- A bare Epson ePOS printer answers on **HTTP** by default.
- Browsers enforce a security rule called **mixed content**: a page loaded over
  HTTPS may **not** make requests to plain-HTTP URLs. The browser silently
  blocks the request to `http://192.168.1.51/...`.

Result: the POS appears to do nothing, or you get a printing error, even though
the printer is perfectly reachable on the LAN.

## 5.2 The fix: reach the printer over HTTPS

The printer can also answer over **HTTPS** — but it uses a **self-signed
certificate**, which the browser distrusts until a human accepts it once.

### Step 1 — confirm the printer answers on HTTPS

In the browser **on a POS device**, visit:

```
https://<printer_ip>/
```

You will see a "Your connection is not private" / "Not secure" warning. That is
expected — it is the printer's self-signed certificate.

### Step 2 — accept / trust the certificate

Click through the warning (e.g. **Advanced → Proceed to `<ip>` (unsafe)**). On
some Epson models you can download the certificate and install it into the OS /
browser trust store for a permanent, warning-free trust. Either way, after this
the browser will allow HTTPS requests from the Odoo page to the printer.

> You must do this **once per browser/device** that runs the POS, and again if
> you wipe the browser profile or replace the device.

### Step 3 — make sure Odoo targets the printer correctly

In the printer config, the **Epson Printer IP Address** field accepts either:

- the **local IP** (e.g. `192.168.1.51`), or
- the printer's **serial number** if you enable **"Automatic Certificate
  Update"** in the printer's own settings, in which case Odoo derives a
  certified domain for it (this is how Odoo's
  `format_epson_certified_domain()` helper works under the hood).

The serial-number / certified-domain route is the most robust way to avoid the
manual certificate dance on newer Epson firmware. Check your printer model's
support.

## 5.3 Odoo's official guidance

Odoo documents this exact issue:

- *ePOS printers* — configuration overview.
- *Self-signed certificate for ePOS printers* — the certificate procedure.

(See the Odoo 18 documentation under *Point of Sale → Configuration → ePOS
printers* and *… → Self-signed certificate for ePOS printers*.)

## 5.4 How this module helps you diagnose it

The **Printer Diagnostics** page (`/pos_network_printer/diagnostics`) probes the
printer from the same browser. If the certificate hasn't been accepted yet, the
probe to `https://<ip>/...` fails and the station shows **Unreachable** — with
an **Open printer page** link that takes you straight to `https://<ip>/` so you
can accept the certificate, then re-test. This turns an invisible, confusing
failure into a one-click fix.

## 5.5 IoT Box alternative

If you would rather not manage per-device certificates, the **IoT Box** handles
the printer connection itself and sidesteps the browser mixed-content rule for
those printers. The trade-off is the extra hardware. See
[`04_cloud_lan_networking.md`](04_cloud_lan_networking.md) §4.5.
