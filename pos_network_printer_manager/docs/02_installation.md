# 2. Installation & upgrade

## 2.1 Prerequisites

- Odoo **18.0** (Community or Enterprise).
- The standard addons `point_of_sale`, `pos_restaurant`, and
  `pos_epson_printer` available in your addons path (they ship with Odoo).
- For Epson ePOS: an Epson TM printer with Ethernet/Wi-Fi and ePOS support.
- For generic ESC-POS printers: an Odoo IoT Box on the restaurant LAN.

## 2.2 Install

1. Copy the module into an addons directory that Odoo loads:
   ```bash
   cp -r pos_network_printer_manager /path/to/odoo/addons/
   ```
2. Restart the Odoo service (so the new module is discovered):
   ```bash
   sudo systemctl restart odoo      # or however you run Odoo
   ```
3. In Odoo: **Apps → Update Apps List**.
4. Search for **"Network Printer Manager"** and click **Install**.

The module pulls in `point_of_sale`, `pos_restaurant`, and `pos_epson_printer`
automatically as dependencies.

### On Odoo.sh / Odoo Online (SaaS)

- **Odoo.sh**: add the module to your custom addons repository, push, and it
  will be available to install per database.
- **Odoo Online (the strict SaaS)**: custom modules cannot be installed. You can
  still use the **native** ePOS printing described in the docs, but this
  management layer requires Odoo.sh or self-hosting.

## 2.3 Upgrade

After pulling a new version of the module:

```bash
# Command line
odoo -u pos_network_printer_manager -d <your_database> --stop-after-init
```

or from the UI: **Apps → Network Printer Manager → Upgrade**.

## 2.4 Verify the install

After installing you should see:

- **Point of Sale → Configuration → Printer Jobs** (manager only) — the audit
  log, initially empty.
- **Point of Sale → Configuration → Printer Diagnostics** (manager only) —
  opens the standalone test page.
- On each printer form (*Point of Sale → Orders → Preparation Printers*): a
  **Station** field, location/network notes, and a **Jobs** smart button.
- In **Settings → Point of Sale** (with a POS selected): a **Network Printer
  Manager** section with logging and retry options.

## 2.5 Uninstall

Uninstalling removes the `pos.printer.job` log and the extra fields. It does
**not** remove your printers or their native configuration (those belong to
`point_of_sale`).
