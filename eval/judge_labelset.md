# Judge validation: label 15 claims

For each claim, decide whether the **cited source** supports it, using only that source (its text and the date/version attributes) and no outside knowledge.
Write `y` (every factual statement in the claim is in the source, or a direct paraphrase/simple consequence) or `n` (the claim adds a fact, number, recommendation or interpretation that the source does not contain).
Edit the `Label:` lines, then tell me you're done. The judge's own verdicts are in a separate file and are not shown here.

## 1. (question G04)

**Claim:** The sources contain an E-7022 document titled 'IR cut filter stuck' for the Beacon C2, but its content gives no fix or known-issue confirmation; it only lists pre-escalation steps.

**Cited source** `WIKI-0016#001` (type=wiki, version=n/a, date=2026-08-08):

```
[Product: Beacon C2 Camera | Document: E-7022: IR cut filter stuck | Section: Background]
## Background

The Beacon C2 is a compact network camera for indoor and outdoor use.

## Before you escalate

- Confirm the firmware version and note it in the ticket.
- Check cables and power before changing settings.
- Collect a support bundle if the fault repeats.
- Record the exact error code and the time it happened.
- Ask whether anything changed in the last 24 hours.
```

Label: y

## 2. (question G05)

**Claim:** E-8101 is the error shown when VantaOS agent enrollment fails.

**Cited source** `WIKI-0017#000` (type=wiki, version=n/a, date=2025-08-18):

```
[Product: VantaOS Agent | Document: E-8101: Agent cannot enroll]
# E-8101: Agent cannot enroll

**Q:** VantaOS agent enrollment fails E-8101?

**A:** The enrollment token expired (tokens last 24 hours) or the proxy blocks the console. Generate a new enrollment token in the console. Check the proxy settings under Agent > Network.
```

Label: y

## 3. (question G11)

**Claim:** If the problem persists, upgrade to firmware 2.2, where the rekey bug is fixed.

**Cited source** `WIKI-0003#000` (type=wiki, version=n/a, date=2024-11-09):

```
[Product: VX-100 Edge Router | Document: E-4033: IPsec VPN tunnel flapping]
# E-4033: IPsec VPN tunnel flapping

**Q:** Vpn tunnel up/down all day on vx100?

**A:** Dead peer detection is too aggressive on lossy links. Open VPN > IPsec > Advanced and set the DPD interval to 30 seconds. Set DPD retries to 5. Upgrade to firmware 2.2 where the rekey bug is fixed.
```

Label: y

## 4. (question G03)

**Claim:** Each port can deliver up to 30 W; the E-4130 fault is raised when total draw exceeds 740 W or one device draws more than 30 W.

**Cited source** `WIKI-0005#000` (type=wiki, version=n/a, date=2026-03-16):

```
[Product: VX-200 Managed Switch | Document: E-4130: PoE overload]
# E-4130: PoE overload

**Q:** Poe port down E-4130?

**A:** Total PoE draw exceeded the 740 W budget, or one device drew more than 30 W. Open PoE > Status and check the total draw. Set lower priority on non-critical ports. Move high-power devices to a second switch.
```

Label: n

## 5. (question G03)

**Claim:** The 48P model supplies a total PoE budget of 740 W.

**Cited source** `MAN-VX200#001` (type=manual, version=1.4, date=2025-03-01):

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 2 Specifications]
Parameter | Value
Ports | 24 x 1GbE + 4 SFP+ (VX-200-24); 48 x 1GbE PoE+ + 4 SFP+ (VX-200-48P)
PoE budget | 740 W total on VX-200-48P, 30 W per port
Switching capacity | 176 Gbps
Operating temperature | 0 to 45 C
```

Label: y

## 6. (question G13)

**Claim:** Clock skew of more than 5 minutes between the NAS and the domain controller breaks Kerberos; set the NAS NTP server to the domain controller.

**Cited source** `WIKI-0014#000` (type=wiki, version=n/a, date=2024-09-09):

```
[Product: Atlas NAS-4 | Document: Permission denied for domain users]
# Permission denied for domain users

**Q:** Domain users cant open shares since monday?

**A:** Clock skew of more than 5 minutes between the NAS and the domain controller breaks Kerberos. Set the NAS NTP server to the domain controller. Re-join the domain under Directory > Join.
```

Label: y

## 7. (question G20)

**Claim:** Select Install; stack members upgrade one at a time.

**Cited source** `MAN-VX200#004` (type=manual, version=1.4, date=2025-03-01):

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 4 Procedures > 4.2 Upgrading switch firmware]
Step 1. Upload the image under System > Firmware.
Step 2. Select Install. Stack members upgrade one at a time.
Step 3. Expect about 4 minutes of downtime per member.
```

Label: y

## 8. (question G11)

**Claim:** Dead peer detection is too aggressive on lossy links, so open VPN > IPsec > Advanced and set the DPD interval to 30 seconds.

**Cited source** `WIKI-0003#000` (type=wiki, version=n/a, date=2024-11-09):

```
[Product: VX-100 Edge Router | Document: E-4033: IPsec VPN tunnel flapping]
# E-4033: IPsec VPN tunnel flapping

**Q:** Vpn tunnel up/down all day on vx100?

**A:** Dead peer detection is too aggressive on lossy links. Open VPN > IPsec > Advanced and set the DPD interval to 30 seconds. Set DPD retries to 5. Upgrade to firmware 2.2 where the rekey bug is fixed.
```

Label: y

## 9. (question G13)

**Claim:** Before changing settings, confirm the firmware version and note it in the ticket, and ask whether anything changed in the last 24 hours.

**Cited source** `WIKI-0014#001` (type=wiki, version=n/a, date=2024-09-09):

```
[Product: Atlas NAS-4 | Document: Permission denied for domain users | Section: Background]
## Background

The Atlas NAS-4 is a four-bay network storage unit with snapshots and directory integration.

## Before you escalate

- Confirm the firmware version and note it in the ticket.
- Check cables and power before changing settings.
- Collect a support bundle if the fault repeats.
- Record the exact error code and the time it happened.
- Ask whether anything changed in the last 24 hours.
```

Label: n

## 10. (question G18)

**Claim:** One past ticket resolved E-4021 by cloning the old router MAC, renewing the lease, and upgrading to 2.1. The MAC clone was a case-specific step, not a general fix.

**Cited source** `TKT-10286#000` (type=ticket, version=2.0, date=2026-09-14):

```
[Product: VX-100 Edge Router | Version: 2.0 | Document: E-4021 WAN DHCP lease tmieout]
E-4021 WAN DHCP lease tmieout
Symptom: no internet, VX-100 says E-4021
Resolution: Fix - cloned the old router MAC and renewed the lease; also upgraded to 2.1
```

Label: n

## 11. (question G10)

**Claim:** Then move the 5 GHz radio to a non-DFS channel in the 36 to 48 range.

**Cited source** `WIKI-0007#001` (type=wiki, version=n/a, date=2024-06-14):

```
[Product: VX-300 Wi-Fi Access Point | Document: DFS channels and radar events | Section: Fix]
## Fix

1. Check Wireless > Events for a radar detect entry.
2. Move the 5 GHz radio to a non-DFS channel (36 to 48).

## Background

The VX-300 is a ceiling-mount Wi-Fi access point that supports meshing and runs without a controller.
```

Label: y

## 12. (question G01)

**Claim:** First, check that the cable is in port 5, which is labelled WAN.

**Cited source** `MAN-VX100-v2#007` (type=manual, version=2.2, date=2025-06-10):

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: VX-100 Edge Router User Guide | Section: 5 Error codes]
Code | Meaning | Action
E-4021 | WAN DHCP lease timeout | Check that the cable is in port 5 (labelled WAN). Clone the MAC address of the previous router under WAN > MAC.
```

Label: y

## 13. (question G18)

**Claim:** The release notes say this E-4021 issue is fixed in firmware 2.1, so upgrading from 2.0 addresses it.

**Cited source** `RN-VX100-2.0#000` (type=release_note, version=2.0, date=2025-06-10):

```
[Product: VX-100 Edge Router | Version: 2.0 | Document: VX-100 Edge Router Release Notes 2.0]
1 Changes
Default admin address is now 192.168.8.1 (was 192.168.1.1).
Factory reset now requires holding RESET for 15 seconds (was 10).
USB firmware flashing removed. Images are installed from System > Firmware and are signature checked.
2 Known issues
Error E-4021 can appear without a real WAN fault (DHCP retry timer). Fixed in 2.1.
3 Minor improvements
The event log now keeps its order after a clock change.
Corrected the unit shown for temperature in the status page.
Corrected a spelling error in the log viewer.
Improved stability of the web interface under many open sessions.
Improved accuracy of the uptime counter.
4 Upgrade notes
Upgrade notes. Back up the configuration before you upgrade. Do not remove power during the upgrade.
After the unit restarts, clear the browser cache and sign in again. If you need to go back, contact support
before you try to install an older image.
```

Label: y

## 14. (question G01)

**Claim:** Release notes 2.0 say E-4021 can appear without a real WAN fault and that this was fixed in 2.1, so check the firmware version before treating it as a WAN fault.

**Cited source** `RN-VX100-2.0#000` (type=release_note, version=2.0, date=2025-06-10):

```
[Product: VX-100 Edge Router | Version: 2.0 | Document: VX-100 Edge Router Release Notes 2.0]
1 Changes
Default admin address is now 192.168.8.1 (was 192.168.1.1).
Factory reset now requires holding RESET for 15 seconds (was 10).
USB firmware flashing removed. Images are installed from System > Firmware and are signature checked.
2 Known issues
Error E-4021 can appear without a real WAN fault (DHCP retry timer). Fixed in 2.1.
3 Minor improvements
The event log now keeps its order after a clock change.
Corrected the unit shown for temperature in the status page.
Corrected a spelling error in the log viewer.
Improved stability of the web interface under many open sessions.
Improved accuracy of the uptime counter.
4 Upgrade notes
Upgrade notes. Back up the configuration before you upgrade. Do not remove power during the upgrade.
After the unit restarts, clear the browser cache and sign in again. If you need to go back, contact support
before you try to install an older image.
```

Label: n

## 15. (question G01)

**Claim:** If the cable is correct, clone the MAC address of the previous router under WAN > MAC.

**Cited source** `MAN-VX100-v2#007` (type=manual, version=2.2, date=2025-06-10):

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: VX-100 Edge Router User Guide | Section: 5 Error codes]
Code | Meaning | Action
E-4021 | WAN DHCP lease timeout | Check that the cable is in port 5 (labelled WAN). Clone the MAC address of the previous router under WAN > MAC.
```

Label: y
