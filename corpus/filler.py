"""Realistic bulk text for manuals, release notes and wiki pages.

Pure data plus small assemblers. Nothing here may state a fact that the planted
conflicts or absent-topic list depend on (planted.py scans for that).
Defaults that overlap with facts (storm control 5 %, DPD 10 s, 14 snapshots) match them.
"""
import random

GENERIC_PARAMS = [
    ("Hostname", "vantera-device", "1-32 chars", "Name shown on the login page and in log messages."),
    ("Time zone", "UTC", "any IANA zone", "Used for log timestamps and scheduled tasks."),
    ("NTP server", "pool.ntp.example", "hostname", "Time source. Certificate checks fail when the clock is wrong."),
    ("Syslog server", "none", "host:port", "Remote log destination. Leave empty to keep logs on the device."),
    ("Syslog level", "warning", "error to debug", "Lowest severity that is sent to the log destination."),
    ("SNMP version", "v3", "v2c, v3", "Version v2c is read-only. Use v3 for any write access."),
    ("SNMP community", "none", "1-32 chars", "Only used with SNMP v2c."),
    ("Session timeout", "15 min", "1-120 min", "Idle time before the administrator session is closed."),
    ("Login lockout", "5 attempts", "3-10", "Failed logins before a 10 minute lockout of that account."),
    ("Password minimum length", "10", "8-64", "Applies to local administrator accounts."),
    ("Auto-update check", "weekly", "off, daily, weekly", "How often the device looks for new firmware. It never installs by itself."),
    ("Log retention", "30 days", "7-365 days", "Local log files older than this are removed."),
    ("Configuration backup", "manual", "manual, daily", "Daily writes a backup of the configuration to local flash."),
    ("LED brightness", "100 %", "0-100 %", "Lower it to dim status LEDs. Error LEDs always stay at full brightness."),
    ("HTTPS port", "443", "1-65535", "Port used by the web interface."),
    ("SSH access", "off", "off, LAN only", "Enables command-line access."),
    ("Banner text", "empty", "up to 200 chars", "Legal notice shown before login."),
    ("Support bundle level", "standard", "standard, extended", "Amount of detail collected when you create a support bundle."),
    ("Contact email", "none", "email address", "Receives alert mail from the device."),
    ("Alert mail interval", "60 min", "5-1440 min", "Minimum time between repeated alerts for the same condition."),
]
PRODUCT_PARAMS = {
    "vx100": [("DPD interval", "10 s", "5-120 s", "How often a VPN peer is checked for liveness."),
              ("DPD retries", "3", "1-10", "Missed checks before the tunnel is declared down."),
              ("WAN MTU", "1500", "576-1500", "Largest packet sent on the WAN interface."),
              ("MAC clone", "off", "on, off", "Presents another MAC address to the ISP."),
              ("Firewall default policy", "deny inbound", "deny inbound, allow all", "Applied to traffic from the WAN that matches no rule."),
              ("NAT session timeout", "300 s", "30-3600 s", "Idle time before a translation is removed.")],
    "vx200": [("Storm control threshold", "5 %", "1-20 %", "Broadcast share of port bandwidth that disables a port."),
              ("Spanning tree mode", "RSTP", "STP, RSTP, MSTP", "Loop prevention protocol."),
              ("PoE priority", "low", "low, high, critical", "Order in which ports are powered when the budget is short."),
              ("Port mirroring", "off", "off, on", "Copies traffic from one port to another for analysis."),
              ("MAC aging time", "300 s", "10-1000000 s", "Time before an idle address is removed from the table."),
              ("Jumbo frames", "off", "off, on", "Allows frames up to 9216 bytes.")],
    "vx300": [("Channel width, 5 GHz", "80 MHz", "20, 40, 80 MHz", "Wider channels are faster but more exposed to interference."),
              ("Transmit power", "auto", "auto, 1-23 dBm", "Lower it in dense deployments."),
              ("Band steering", "on", "on, off", "Moves capable clients to 5 GHz."),
              ("Minimum RSSI", "-75 dBm", "-90 to -60 dBm", "Clients weaker than this are disconnected to encourage roaming."),
              ("Guest isolation", "on", "on, off", "Stops guest clients from talking to each other."),
              ("Mesh role", "auto", "auto, root, node", "Role of the access point in a mesh.")],
    "pulse5": [("Low battery warning", "20 %", "10-50 %", "Remaining charge that triggers the warning tone."),
               ("Auto restart", "on", "on, off", "Restores output when mains returns after a shutdown."),
               ("Output voltage", "230 V", "220, 230, 240 V", "Nominal output voltage."),
               ("Input sensitivity", "normal", "low, normal, high", "Higher sensitivity switches to battery sooner."),
               ("Self-test interval", "14 days", "7-90 days", "Time between automatic short self-tests."),
               ("Load shed outlets", "off", "off, group 2", "Switches group 2 off first when on battery.")],
    "atlas": [("Scrub schedule", "monthly", "off, weekly, monthly", "Checks every block of the array for silent errors."),
              ("Disk standby", "30 min", "off, 10-120 min", "Idle time before disks spin down."),
              ("Snapshot retention", "14", "1-100", "Number of snapshots kept per volume."),
              ("Share protocol", "SMB3", "SMB2, SMB3", "Minimum protocol version accepted for file sharing."),
              ("User quota", "off", "off, on", "Enables per-user storage limits."),
              ("Spare disk", "none", "none, hot spare", "Disk that takes over automatically when one fails.")],
}
GLOSSARY = {
    "DPD": "Dead peer detection, a periodic check that a VPN peer is still reachable.",
    "MTU": "Maximum transmission unit, the largest packet a link carries without splitting it.",
    "PoE": "Power over Ethernet, power delivered to a device over its network cable.",
    "RSTP": "Rapid spanning tree protocol, which blocks redundant paths to prevent loops.",
    "DFS": "Dynamic frequency selection, rules that make Wi-Fi yield to radar on some channels.",
    "RAID": "Redundant array of independent disks, several disks acting as one volume.",
    "Snapshot": "A read-only point-in-time copy of a volume.",
    "PPPoE": "Point-to-point protocol over Ethernet, a login method used by some ISPs.",
    "DHCP": "Dynamic host configuration protocol, which hands out IP addresses.",
    "SSID": "Service set identifier, the name of a Wi-Fi network.",
    "VA": "Volt-amperes, the apparent power rating of a UPS.",
    "RMA": "Return merchandise authorisation, the process for returning a faulty unit.",
}
INSTALL = {
    "unpack": "Unpack the unit and check the contents against the packing list. Keep the box for returns.",
    "site": "Choose a dry, ventilated location with an ambient temperature of 0 to 45 C. Leave 5 cm free at the sides and rear.",
    "mount": "Fit the supplied mounting hardware. For a shelf install, attach the rubber feet. For a rack or wall install, use all four screws.",
    "cable": "Connect the network cables. Use Cat5e or better, and keep each run under 100 m.",
    "power": "Connect power last. Use only the supplied power cord or adapter.",
    "wait": "Wait for the status LED to settle. A first start can take up to 3 minutes.",
}
MAINT = [("Check the firmware version", "every 3 months"), ("Back up the configuration", "before every change"),
         ("Clean air vents with dry air", "every 6 months"), ("Review the event log", "monthly"),
         ("Test the recovery procedure", "once a year")]
REG = [
    "This equipment has been tested and found to comply with the limits for a Class B digital device. Operation is subject to the condition that it does not cause harmful interference.",
    "Do not modify the equipment. Changes not approved by Vantera Systems can void the user's authority to operate it.",
    "At the end of its life, dispose of the unit through a licensed electronic waste service. Do not put it in household waste.",
    "For support, contact your Vantera reseller or open a case in the support portal. Have the serial number and firmware version ready.",
    "All trademarks belong to their owners. Specifications can change without notice.",
]
BLURB = {
    "vx100": "The VX-100 is a small-office edge router with a single WAN port, four LAN ports and IPsec VPN.",
    "vx200": "The VX-200 is a managed access switch for offices. The 48P model supplies PoE+ to phones, cameras and access points.",
    "vx300": "The VX-300 is a ceiling-mount Wi-Fi access point that supports meshing and runs without a controller.",
    "pulse5": "The Pulse-5 is a line-interactive UPS for network closets and small servers.",
    "atlas": "The Atlas NAS-4 is a four-bay network storage unit with snapshots and directory integration.",
    "beacon": "The Beacon C2 is a compact network camera for indoor and outdoor use.",
    "vantaos": "VantaOS Agent is the endpoint agent that reports to the Vanta Cloud Console.",
    "console": "The Vanta Cloud Console manages devices, users and tokens from the browser.",
}
CHECKLIST = ["Confirm the firmware version and note it in the ticket.", "Check cables and power before changing settings.",
             "Collect a support bundle if the fault repeats.", "Record the exact error code and the time it happened.",
             "Ask whether anything changed in the last 24 hours."]
EDITORS = ["M. Okafor", "L. Haddad", "T. Nguyen", "S. Petrov", "A. Lindqvist"]
MINOR = ["Improved stability of the web interface under many open sessions.", "Corrected a spelling error in the log viewer.",
         "Reduced time to open the status page.", "Updated the bundled certificate list.",
         "Fixed a rare crash when exporting the configuration.", "Improved accuracy of the uptime counter.",
         "The event log now keeps its order after a clock change.", "Corrected the unit shown for temperature in the status page."]
UPGRADE = ("Upgrade notes. Back up the configuration before you upgrade. Do not remove power during the upgrade. "
           "After the unit restarts, clear the browser cache and sign in again. If you need to go back, contact support before you try to install an older image.")


def manual_extra(product, start_no, rng_seed):
    """Sections appended to a manual. Seeded per product so v1 and v2 share the same filler."""
    rng = random.Random(f"{rng_seed}-{product}")
    rows = GENERIC_PARAMS[:] + PRODUCT_PARAMS.get(product, [])
    rng.shuffle(rows)
    n = start_no
    secs = [(f"{n} Installation", [("steps", list(INSTALL.values()))])]
    n += 1
    secs.append((f"{n} Configuration reference",
                 [("p", "Defaults apply after a factory reset. Ranges are enforced by the interface."),
                  ("table", ["Setting", "Default", "Range", "Description"], [list(r) for r in rows], [90, 60, 80, 250])]))
    n += 1
    secs.append((f"{n} Maintenance", [("table", ["Task", "Interval"], [list(m) for m in MAINT], [250, 150])]))
    n += 1
    secs.append((f"{n} Glossary", [("table", ["Term", "Meaning"], [[k, v] for k, v in GLOSSARY.items()], [80, 400])]))
    n += 1
    secs.append((f"{n} Regulatory and disposal", [("p", t) for t in REG]))
    return secs


def release_extra(product, rng_seed, version):
    rng = random.Random(f"{rng_seed}-{product}-{version}")
    return [("Minor improvements", [("p", m) for m in rng.sample(MINOR, 5)]), ("Upgrade notes", [("p", UPGRADE)])]


def wiki_extra(product, rng):
    hist = "\n".join(f"| {2024 + rng.randrange(3)}-{rng.randrange(1, 13):02d}-{rng.randrange(1, 28):02d} | {rng.choice(EDITORS)} | {rng.choice(['Clarified wording', 'Added screenshot reference', 'Fixed a typo', 'Updated link'])} |"
                     for _ in range(3))
    chk = "\n".join(f"- {c}" for c in CHECKLIST)
    blurb = BLURB.get(product, "")
    return f"\n## Background\n\n{blurb}\n\n## Before you escalate\n\n{chk}\n\n## Change history\n\n| Date | Editor | Change |\n|---|---|---|\n{hist}\n"
