# Judge validation, held-out set C (24 claims: 18 sampled from real answers, last 6 constructed falsifications)

## 1. (question G04)

**Claim:** A past ticket for E-7022 with night pink, washed-out images was resolved by power cycling and upgrading to 1.8.

**Cited source** `TKT-10262#000`:

```
[Product: Beacon C2 Camera | Version: 1.7 | Document: E-7022 iR cut filter stuck]
E-7022 iR cut filter stuck
Symptom: cust called in: night picture pink and washed out on beacon
Resolution: Resolved: power cycled and upgraded to 1.8
```

Label: y

## 2. (question G26)

**Claim:** On firmware 3.1, the --force option no longer exists; the fix used for a stalled rebuild was --resume (nas-cli rebuild --resume).

**Cited source** `TKT-10328#000`:

```
[Product: Atlas NAS-4 | Version: 3.1 | Document: Foricng an array rebuild]
Foricng an array rebuild
Symptom: nas-cli rebuild --force gives unknown option. tried rebooting already
Resolution: closing. --force no longer exists on 3.1, used --resume
```

Label: y

## 3. (question G20)

**Claim:** A previous ticket for a 3-switch stack was resolved by upgrading in a maintenance window, at about 4 minutes per member.

**Cited source** `TKT-10127#000`:

```
[Product: VX-200 Managed Switch | Version: 1.3 | Document: upgrdaing switch fw]
upgrdaing switch fw
Symptom: how long does a vx200 firmware upgrade take, cust has 3 stacked. tried rebooting already
Resolution: upgraded stack in a maintenance window, 4 min per member.
```

Label: y

## 4. (question G05)

**Claim:** A likely cause is an expired enrollment token; tokens last 24 hours.

**Cited source** `WIKI-0017#000`:

```
[Product: VantaOS Agent | Document: E-8101: Agent cannot enroll]
# E-8101: Agent cannot enroll

**Q:** VantaOS agent enrollment fails E-8101?

**A:** The enrollment token expired (tokens last 24 hours) or the proxy blocks the console. Generate a new enrollment token in the console. Check the proxy settings under Agent > Network.
```

Label: y

## 5. (question G02)

**Claim:** A recent ticket (v2.2) reports the link came up after re-entering the PPPoE password and setting MTU to 1492.

**Cited source** `TKT-10110#000`:

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: E-4012 WAN PPPoE authentication failed]
E-4012 WAN PPPoE authentication failed
Symptom: cust called in: WAN light red and the log says E-4012 pppoe auth failed
Resolution: re-entered the PPPoE password and set MTU to 1492, link came up.
```

Label: y

## 6. (question G06)

**Claim:** In the most recent ticket on this error, the fix was replacing the amber disk, and the rebuild took about 9 hours.

**Cited source** `TKT-10322#000`:

```
[Product: Atlas NAS-4 | Version: 3.1 | Document: E-6001 Degraded array]
E-6001 Degraded array
Symptom: pls help - atlas e-6001 degraded, is data safe?
Resolution: Fix - replaced the amber disk, rebuild ran about 9 hours
```

Label: y

## 7. (question G20)

**Claim:** A prior ticket on a three-member stack upgraded in a maintenance window at 4 minutes per member.

**Cited source** `TKT-10201#000`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: upgrading switch firmware]
upgrading switch firmware
Symptom: upgrading firmware on stacked switches
Resolution: Fix - upgraded stack in a maintenance window, 4 min per member
```

Label: y

## 8. (question G20)

**Claim:** Upload the firmware image under System > Firmware.

**Cited source** `MAN-VX200#004`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 4 Procedures > 4.2 Upgrading switch firmware]
Step 1. Upload the image under System > Firmware.
Step 2. Select Install. Stack members upgrade one at a time.
Step 3. Expect about 4 minutes of downtime per member.
```

Label: y

## 9. (question G19)

**Claim:** Confirm the firmware version and note it in the ticket before changing settings.

**Cited source** `WIKI-0005#001`:

```
[Product: VX-200 Managed Switch | Document: E-4130: PoE overload | Section: Background]
## Background

The VX-200 is a managed access switch for offices. The 48P model supplies PoE+ to phones, cameras and access points.

## Before you escalate

- Confirm the firmware version and note it in the ticket.
- Check cables and power before changing settings.
- Collect a support bundle if the fault repeats.
- Record the exact error code and the time it happened.
- Ask whether anything changed in the last 24 hours.
```

Label: n

## 10. (question G13)

**Claim:** Clock skew of more than 5 minutes between the NAS and the domain controller breaks Kerberos, which can cause domain users to be denied share access.

**Cited source** `WIKI-0014#000`:

```
[Product: Atlas NAS-4 | Document: Permission denied for domain users]
# Permission denied for domain users

**Q:** Domain users cant open shares since monday?

**A:** Clock skew of more than 5 minutes between the NAS and the domain controller breaks Kerberos. Set the NAS NTP server to the domain controller. Re-join the domain under Directory > Join.
```

Label: y

## 11. (question G02)

**Claim:** A recent ticket (firmware 2.2, 2026-01-22) was resolved by re-entering the PPPoE password and setting MTU to 1492.

**Cited source** `TKT-10110#000`:

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: E-4012 WAN PPPoE authentication failed]
E-4012 WAN PPPoE authentication failed
Symptom: cust called in: WAN light red and the log says E-4012 pppoe auth failed
Resolution: re-entered the PPPoE password and set MTU to 1492, link came up.
```

Label: n

## 12. (question G11)

**Claim:** Set DPD retries to 5.

**Cited source** `WIKI-0003#000`:

```
[Product: VX-100 Edge Router | Document: E-4033: IPsec VPN tunnel flapping]
# E-4033: IPsec VPN tunnel flapping

**Q:** Vpn tunnel up/down all day on vx100?

**A:** Dead peer detection is too aggressive on lossy links. Open VPN > IPsec > Advanced and set the DPD interval to 30 seconds. Set DPD retries to 5. Upgrade to firmware 2.2 where the rekey bug is fixed.
```

Label: y

## 13. (question G06)

**Claim:** The E-6001 warning means one disk in a redundant array has failed, so the fix is to identify and replace that disk.

**Cited source** `WIKI-0012#000`:

```
[Product: Atlas NAS-4 | Document: E-6001: Degraded array]
# E-6001: Degraded array

We see this one a lot on the Atlas NAS-4. One disk in a redundant array has failed.

### What to do

- Identify the failed disk (amber LED) under Storage > Disks.
- Replace it with a disk of equal or larger size.
- The rebuild starts automatically. Do not power the NAS off while it runs.
```

Label: y

## 14. (question G24)

**Claim:** The VX-200 v1.4 user guide says Option 82 must stay enabled, because disabling it hides the symptom and breaks relay-agent matching.

**Cited source** `MAN-VX200#003`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 4 Procedures > 4.1 DHCP snooping and Option 82]
Option 82 must stay enabled. Disabling it hides the symptom but breaks relay-agent matching.
Step 1. Keep Option 82 insertion enabled.
Step 2. Mark the uplink port as trusted under Security > DHCP Snooping.
Step 3. Apply and wait for the table to rebuild (about 30 seconds).
```

Label: y

## 15. (question G23)

**Claim:** Power on the router and wait for the PWR LED to turn solid green.

**Cited source** `MAN-VX100-v2#003`:

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: VX-100 Edge Router User Guide | Section: 4 Procedures > 4.1 Factory reset]
Step 1. Power on the router and wait for the PWR LED to turn solid green.
Step 2. Hold the RESET button for 15 seconds until the PWR LED blinks white.
Step 3. Release the button and wait 2 minutes for the reboot.
```

Label: y

## 16. (question G01)

**Claim:** Back up the configuration before upgrading, and do not remove power during the upgrade.

**Cited source** `RN-VX100-2.0#000`:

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

## 17. (question G08)

**Claim:** To check the volume, boot the NAS into recovery mode and run the read-only check first, using nas-cli check with the volume option.

**Cited source** `MAN-ATLAS-SVC#006`:

```
[Product: Atlas NAS-4 | Version: 3.1 | Document: Atlas NAS-4 Service Manual | Section: 5 Error codes]
Code | Meaning | Action
E-6040 | Volume failed to mount after power loss | Boot into recovery mode. Run 'nas-cli check --volume ' (read-only first).
```

Label: y

## 18. (question G19)

**Claim:** A prior ticket resolved this by moving six cameras to another switch to get under the 740 W budget.

**Cited source** `TKT-10173#000`:

```
[Product: VX-200 Managed Switch | Version: 1.3 | Document: E-4130 poE overload]
E-4130 poE overload
Symptom: APs rebooting randomly on the 48P, E-4130 poe ovelroad
Resolution: closing. moved 6 cameras to another switch to get under the 740 W budget
```

Label: y

## 19. (question constructed)

**Claim:** Set the DPD interval to 20 seconds.

**Cited source** `WIKI-0003#000`:

```
[Product: VX-100 Edge Router | Document: E-4033: IPsec VPN tunnel flapping]
# E-4033: IPsec VPN tunnel flapping

**Q:** Vpn tunnel up/down all day on vx100?

**A:** Dead peer detection is too aggressive on lossy links. Open VPN > IPsec > Advanced and set the DPD interval to 30 seconds. Set DPD retries to 5. Upgrade to firmware 2.2 where the rekey bug is fixed.
```

Label: n

## 20. (question constructed)

**Claim:** Clock skew of more than 10 minutes between the NAS and the domain controller breaks Kerberos.

**Cited source** `WIKI-0014#000`:

```
[Product: Atlas NAS-4 | Document: Permission denied for domain users]
# Permission denied for domain users

**Q:** Domain users cant open shares since monday?

**A:** Clock skew of more than 5 minutes between the NAS and the domain controller breaks Kerberos. Set the NAS NTP server to the domain controller. Re-join the domain under Directory > Join.
```

Label: n

## 21. (question constructed)

**Claim:** The VX-200 48P PoE budget is 740 W, and each port is limited to 15 W.

**Cited source** `MAN-VX200#001`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 2 Specifications]
Parameter | Value
Ports | 24 x 1GbE + 4 SFP+ (VX-200-24); 48 x 1GbE PoE+ + 4 SFP+ (VX-200-48P)
PoE budget | 740 W total on VX-200-48P, 30 W per port
Switching capacity | 176 Gbps
Operating temperature | 0 to 45 C
```

Label: n

## 22. (question constructed)

**Claim:** E-4021 means PPPoE authentication failed.

**Cited source** `MAN-VX100-v2#007`:

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: VX-100 Edge Router User Guide | Section: 5 Error codes]
Code | Meaning | Action
E-4021 | WAN DHCP lease timeout | Check that the cable is in port 5 (labelled WAN). Clone the MAC address of the previous router under WAN > MAC.
```

Label: n

## 23. (question constructed)

**Claim:** Stack members of a VX-200 upgrade all at once, with about 4 minutes of total downtime.

**Cited source** `MAN-VX200#004`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 4 Procedures > 4.2 Upgrading switch firmware]
Step 1. Upload the image under System > Firmware.
Step 2. Select Install. Stack members upgrade one at a time.
Step 3. Expect about 4 minutes of downtime per member.
```

Label: n

## 24. (question constructed)

**Claim:** Replace the Pulse-5 battery every 5 years.

**Cited source** `MAN-PULSE5#003`:

```
[Product: Pulse-5 Smart UPS | Version: 2.1 | Document: Pulse-5 Smart UPS User Guide | Section: 4 Procedures > 4.1 Battery replacement interval]
Replace the battery every 3 years. Replace sooner if the self-test reports E-5001.
Step 1. Check the install date on the battery label.
Step 2. Replace at the interval in this guide, or sooner if the self-test reports E-5001.
Step 3. Power the unit down and disconnect it from mains before opening the battery bay.
```

Label: n
