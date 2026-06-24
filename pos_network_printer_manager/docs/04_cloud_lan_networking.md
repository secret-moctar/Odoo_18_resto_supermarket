# 4. Cloud Odoo + local-network printers — the networking, in depth

This document answers the original question directly:

> *"We provide an online (cloud) Odoo 18 solution and want to integrate with a
> restaurant that has multiple printers printing to different places. Printers
> are configured by IP and must be on the same local network because they have
> no public IP. Does Odoo 18 have a built-in solution?"*

**Short answer: yes**, because Odoo 18 prints from the **browser**, not the
server. Long answer below.

## 4.1 Why no public IP is needed

The printers are reached by the **cashier's browser**, which is physically
inside the restaurant on the same LAN as the printers. The cloud server only
serves the web app. So the trust/connectivity boundary is:

```
┌─────────────────────── Internet ───────────────────────┐
│                                                         │
│   Browser (in restaurant)  ⇄ HTTPS ⇄  Cloud Odoo server │
│        │                                                │
└────────┼────────────────────────────────────────────────┘
         │ LAN (private 192.168.x.x / 10.x.x.x)
         ▼
   ┌───────────┬───────────┬───────────────┐
   │ Kitchen   │ Bar       │ Dessert       │
   │ .51       │ .52       │ .53           │
   └───────────┴───────────┴───────────────┘
```

The cloud server and the printers **never connect to each other**. Therefore:

- ✅ No public IP on the printers.
- ✅ No port forwarding.
- ✅ No VPN (for ePOS browser printing).
- ✅ The printers' private IPs are exactly what you put in Odoo.

The one requirement: **the device running the POS browser must be on the same
LAN (and subnet) as the printers.**

## 4.2 Give every printer a stable IP

The single biggest cause of "it stopped printing" is a printer whose IP changed
because it was handed out by DHCP. Fix it one of two ways:

1. **DHCP reservation (recommended):** on the router, bind the printer's MAC
   address to a fixed IP. The printer keeps using DHCP but always gets the same
   address. Centralized and easy to audit.
2. **Static IP on the printer:** set the IP in the printer's own network
   settings. Make sure it is **outside** the router's DHCP pool to avoid
   collisions.

Record each printer's IP, MAC and switch port in the **Network Notes** field on
its `pos.printer` record so support can find it later.

## 4.3 Same subnet, please

The POS device and the printers must be able to reach each other directly. In
practice this means **the same subnet/VLAN**, or routing/firewall rules that
explicitly allow the POS device to reach the printer IPs on the ePOS port
(TCP **80**/**443**, and **8043** on some models).

If you segment the network (e.g. a separate VLAN for payment/POS devices and
another for printers), you must add a firewall rule permitting POS → printer
traffic on those ports. Otherwise the browser's request is dropped and you get
"Unreachable" in the diagnostics page.

## 4.4 Wi-Fi vs Ethernet

Prefer **Ethernet** for printers. Wi-Fi printers drop off the network, change
behaviour on AP roaming, and are the usual suspect behind intermittent missing
tickets. If Wi-Fi is unavoidable, lock the printer to a strong AP and give it a
reserved IP.

## 4.5 Where the IoT Box fits

If some printers are **not** ePOS-capable (generic USB / serial / older ESC-POS
network printers), put an **Odoo IoT Box** on the LAN:

```
Browser ⇄ Cloud Odoo (HTTPS)
   │
   └─ LAN ─► IoT Box ─► USB/Network ESC-POS printers
```

The browser (or, for some flows, the server via the IoT box's connection) talks
to the IoT box on the LAN; the IoT box drives the printer. The printers still
need no public IP. Trade-off: one more device to power, update and monitor.

For a restaurant that can standardise on **Epson ePOS** printers, you can skip
the IoT Box entirely — that is the leanest cloud setup.

## 4.6 As the hosting integrator: a repeatable rollout

1. Standardise on Epson ePOS printers where possible.
2. At install time, set DHCP reservations for every printer; document IP + MAC +
   location in the printer's Network Notes.
3. Ensure the POS tablets/PCs are on the same subnet as the printers.
4. Pre-accept each printer's HTTPS certificate on every POS device (see
   [`05_https_certificates.md`](05_https_certificates.md)) — do this once per
   device during setup.
5. Run **Printer Diagnostics** from a POS device; confirm all green.
6. Turn on **Log Printer Jobs** so you can monitor every restaurant's printer
   health from your central cloud back office.

## 4.7 What you do *not* need to build

You do **not** need to build a relay server, a tunnel, a local print agent, or a
public endpoint for the printers. Odoo 18's browser-driven ePOS printing already
solves the "no public IP" problem natively. This module simply makes that setup
observable and supportable at scale.
