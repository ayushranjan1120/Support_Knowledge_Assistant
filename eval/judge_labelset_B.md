# Judge validation, held-out set B (26 claims: 20 sampled from real answers, last 6 constructed falsifications)

## 1. (question G02)

**Claim:** Power the ISP modem off for 30 seconds, then on again.

**Cited source** `WIKI-0001#000`:

```
[Product: VX-100 Edge Router | Document: E-4012: WAN PPPoE authentication failed]
# E-4012: WAN PPPoE authentication failed

We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.

### What to do

- Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
- Set the MTU to 1492.
- Power the ISP modem off for 30 seconds, then on again.
```

Label: y

## 2. (question G07)

**Claim:** E-4210 means radio calibration failure. First step is to reboot the access point.

**Cited source** `WIKI-0006#000`:

```
[Product: VX-300 Wi-Fi Access Point | Document: E-4210: Radio calibration failure]
# E-4210: Radio calibration failure

**Q:** Vx300 5ghz radio dead after reboot E-4210?

**A:** The radio failed calibration at boot. Reboot the access point. If E-4210 returns after two reboots, start an RMA.
```

Label: y

## 3. (question G19)

**Claim:** If the fault repeats, collect a support bundle, and ask whether anything changed in the last 24 hours.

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

Label: y

## 4. (question G25)

**Claim:** Check the install date on the battery label to see how old the battery is.

**Cited source** `MAN-PULSE5#003`:

```
[Product: Pulse-5 Smart UPS | Version: 2.1 | Document: Pulse-5 Smart UPS User Guide | Section: 4 Procedures > 4.1 Battery replacement interval]
Replace the battery every 3 years. Replace sooner if the self-test reports E-5001.
Step 1. Check the install date on the battery label.
Step 2. Replace at the interval in this guide, or sooner if the self-test reports E-5001.
Step 3. Power the unit down and disconnect it from mains before opening the battery bay.
```

Label: y

## 5. (question G02)

**Claim:** Set the MTU to 1492.

**Cited source** `WIKI-0001#000`:

```
[Product: VX-100 Edge Router | Document: E-4012: WAN PPPoE authentication failed]
# E-4012: WAN PPPoE authentication failed

We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.

### What to do

- Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
- Set the MTU to 1492.
- Power the ISP modem off for 30 seconds, then on again.
```

Label: y

## 6. (question G03)

**Claim:** To diagnose, open PoE > Status and check the total draw.

**Cited source** `MAN-VX200#006`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 5 Error codes]
Code | Meaning | Action
E-4130 | PoE overload | Open PoE > Status and check the total draw. Set lower priority on non-critical ports.
```

Label: y

## 7. (question G05)

**Claim:** In recent tickets (7.0 and 7.1), E-8101 was resolved by issuing a new token because the old one was 3 days old.

**Cited source** `TKT-10237#000`:

```
[Product: VantaOS Agent | Version: 7.1 | Document: E-8101 agent cnanot enroll]
E-8101 agent cnanot enroll
Symptom: VantaOS agent enrollment fails E-8101. tried rebooting already
Resolution: token was 3 days old, issued a new one.
```

Label: n

## 8. (question G23)

**Claim:** Step 1: Power on the router and wait for the PWR LED to turn solid green.

**Cited source** `MAN-VX100-v2#003`:

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: VX-100 Edge Router User Guide | Section: 4 Procedures > 4.1 Factory reset]
Step 1. Power on the router and wait for the PWR LED to turn solid green.
Step 2. Hold the RESET button for 15 seconds until the PWR LED blinks white.
Step 3. Release the button and wait 2 minutes for the reboot.
```

Label: y

## 9. (question G04)

**Claim:** If the error returns after the fix, collect the support log before escalating.

**Cited source** `WIKI-0016#000`:

```
[Product: Beacon C2 Camera | Document: E-7022: IR cut filter stuck]
# E-7022: IR cut filter stuck

We see this one a lot on the Beacon C2 Camera. The IR cut filter did not switch.

### What to do

- Power cycle the camera.
- Upgrade to firmware 1.8 where the filter driver is fixed.

### Notes

If it comes back after the fix, collect the support log before escalating.
```

Label: y

## 10. (question G26)

**Claim:** On Atlas NAS-4 version 3.1, the stalled rebuild was resolved by using --resume, since --force no longer exists on 3.1.

**Cited source** `TKT-10328#000`:

```
[Product: Atlas NAS-4 | Version: 3.1 | Document: Foricng an array rebuild]
Foricng an array rebuild
Symptom: nas-cli rebuild --force gives unknown option. tried rebooting already
Resolution: closing. --force no longer exists on 3.1, used --resume
```

Label: y

## 11. (question G22)

**Claim:** The default snapshot schedule on Atlas NAS-4 version 3.0 is nightly at 02:00, keeping 14 snapshots.

**Cited source** `RN-ATLAS-3.0#000`:

```
[Product: Atlas NAS-4 | Version: 3.0 | Document: Atlas NAS-4 Release Notes 3.0]
1 Changes
New snapshot engine. Default schedule is nightly at 02:00, 14 kept.
2 Known issues
A rebuild can rarely stall after a disk swap. Restart the rebuild from the CLI.
3 Minor improvements
Improved stability of the web interface under many open sessions.
Updated the bundled certificate list.
Reduced time to open the status page.
Corrected the unit shown for temperature in the status page.
The event log now keeps its order after a clock change.
4 Upgrade notes
Upgrade notes. Back up the configuration before you upgrade. Do not remove power during the upgrade.
After the unit restarts, clear the browser cache and sign in again. If you need to go back, contact support
before you try to install an older image.
```

Label: y

## 12. (question G19)

**Claim:** For the E-4130 PoE overload error, set lower priority on non-critical ports.

**Cited source** `MAN-VX200#006`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 5 Error codes]
Code | Meaning | Action
E-4130 | PoE overload | Open PoE > Status and check the total draw. Set lower priority on non-critical ports.
```

Label: y

## 13. (question G05)

**Claim:** For the proxy cause, check the proxy settings under Agent > Network.

**Cited source** `WIKI-0017#000`:

```
[Product: VantaOS Agent | Document: E-8101: Agent cannot enroll]
# E-8101: Agent cannot enroll

**Q:** VantaOS agent enrollment fails E-8101?

**A:** The enrollment token expired (tokens last 24 hours) or the proxy blocks the console. Generate a new enrollment token in the console. Check the proxy settings under Agent > Network.
```

Label: y

## 14. (question G07)

**Claim:** The radio failed calibration at boot, which is the cause of E-4210.

**Cited source** `WIKI-0006#000`:

```
[Product: VX-300 Wi-Fi Access Point | Document: E-4210: Radio calibration failure]
# E-4210: Radio calibration failure

**Q:** Vx300 5ghz radio dead after reboot E-4210?

**A:** The radio failed calibration at boot. Reboot the access point. If E-4210 returns after two reboots, start an RMA.
```

Label: y

## 15. (question G24)

**Claim:** After applying the trusted-port change, wait about 30 seconds for the table to rebuild.

**Cited source** `MAN-VX200#003`:

```
[Product: VX-200 Managed Switch | Version: 1.4 | Document: VX-200 Managed Switch User Guide | Section: 4 Procedures > 4.1 DHCP snooping and Option 82]
Option 82 must stay enabled. Disabling it hides the symptom but breaks relay-agent matching.
Step 1. Keep Option 82 insertion enabled.
Step 2. Mark the uplink port as trusted under Security > DHCP Snooping.
Step 3. Apply and wait for the table to rebuild (about 30 seconds).
```

Label: y

## 16. (question G01)

**Claim:** On firmware 2.0, E-4021 can appear without a real WAN fault because of a DHCP retry timer; this is fixed in 2.1, so upgrading may help.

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

## 17. (question G13)

**Claim:** A prior ticket on firmware 3.0 found NTP off by 7 minutes for domain users; fixing NTP and rejoining resolved it.

**Cited source** `TKT-10158#000`:

```
[Product: Atlas NAS-4 | Version: 3.0 | Document: Permission denied for domain users]
Permission denied for domain users
Symptom: aD users get permission denied on the atlas share
Resolution: NTP was off by 7 minutes, fixed and rejoined.
```

Label: y

## 18. (question G05)

**Claim:** A common cause is that the enrollment token expired, since tokens last 24 hours.

**Cited source** `WIKI-0017#000`:

```
[Product: VantaOS Agent | Document: E-8101: Agent cannot enroll]
# E-8101: Agent cannot enroll

**Q:** VantaOS agent enrollment fails E-8101?

**A:** The enrollment token expired (tokens last 24 hours) or the proxy blocks the console. Generate a new enrollment token in the console. Check the proxy settings under Agent > Network.
```

Label: y

## 19. (question G07)

**Claim:** A prior E-4210 ticket on the same symptom (AP radio 2 not coming up) had two reboots fail to clear it, and an RMA was raised.

**Cited source** `TKT-10291#000`:

```
[Product: VX-300 Wi-Fi Access Point | Version: 4.1 | Document: E-4210 Radio calibrtaion failure]
E-4210 Radio calibrtaion failure
Symptom: cust called in: aP radio 2 not coming up, E-4210
Resolution: closing. two reboots did not clear it, RMA raised
```

Label: y

## 20. (question G02)

**Claim:** Open WAN > PPPoE and re-enter the ISP username and password; the password is case sensitive.

**Cited source** `WIKI-0001#000`:

```
[Product: VX-100 Edge Router | Document: E-4012: WAN PPPoE authentication failed]
# E-4012: WAN PPPoE authentication failed

We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.

### What to do

- Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
- Set the MTU to 1492.
- Power the ISP modem off for 30 seconds, then on again.
```

Label: y

## 21. (constructed)

**Claim:** Set the MTU to 1400.

**Cited source** `WIKI-0001#000`:

```
[Product: VX-100 Edge Router | Document: E-4012: WAN PPPoE authentication failed]
# E-4012: WAN PPPoE authentication failed

We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.

### What to do

- Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
- Set the MTU to 1492.
- Power the ISP modem off for 30 seconds, then on again.
```

Label: n

## 22. (constructed)

**Claim:** Power the ISP modem off for 60 seconds, then on again; this usually fixes E-4012 within minutes.

**Cited source** `WIKI-0001#000`:

```
[Product: VX-100 Edge Router | Document: E-4012: WAN PPPoE authentication failed]
# E-4012: WAN PPPoE authentication failed

We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.

### What to do

- Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
- Set the MTU to 1492.
- Power the ISP modem off for 30 seconds, then on again.
```

Label: n

## 23. (constructed)

**Claim:** Step 2: Hold the RESET button for 10 seconds until the PWR LED blinks white.

**Cited source** `MAN-VX100-v2#003`:

```
[Product: VX-100 Edge Router | Version: 2.2 | Document: VX-100 Edge Router User Guide | Section: 4 Procedures > 4.1 Factory reset]
Step 1. Power on the router and wait for the PWR LED to turn solid green.
Step 2. Hold the RESET button for 15 seconds until the PWR LED blinks white.
Step 3. Release the button and wait 2 minutes for the reboot.
```

Label: n

## 24. (constructed)

**Claim:** The default snapshot schedule on Atlas NAS-4 version 3.0 is nightly at 02:00, keeping 30 snapshots.

**Cited source** `RN-ATLAS-3.0#000`:

```
[Product: Atlas NAS-4 | Version: 3.0 | Document: Atlas NAS-4 Release Notes 3.0]
1 Changes
New snapshot engine. Default schedule is nightly at 02:00, 14 kept.
2 Known issues
A rebuild can rarely stall after a disk swap. Restart the rebuild from the CLI.
3 Minor improvements
Improved stability of the web interface under many open sessions.
Updated the bundled certificate list.
Reduced time to open the status page.
Corrected the unit shown for temperature in the status page.
The event log now keeps its order after a clock change.
4 Upgrade notes
Upgrade notes. Back up the configuration before you upgrade. Do not remove power during the upgrade.
After the unit restarts, clear the browser cache and sign in again. If you need to go back, contact support
before you try to install an older image.
```

Label: n

## 25. (constructed)

**Claim:** If E-4210 returns after two reboots, replace the antenna.

**Cited source** `WIKI-0006#000`:

```
[Product: VX-300 Wi-Fi Access Point | Document: E-4210: Radio calibration failure]
# E-4210: Radio calibration failure

**Q:** Vx300 5ghz radio dead after reboot E-4210?

**A:** The radio failed calibration at boot. Reboot the access point. If E-4210 returns after two reboots, start an RMA.
```

Label: n

## 26. (constructed)

**Claim:** Always back up the configuration before rebooting the access point for E-4210.

**Cited source** `WIKI-0006#000`:

```
[Product: VX-300 Wi-Fi Access Point | Document: E-4210: Radio calibration failure]
# E-4210: Radio calibration failure

**Q:** Vx300 5ghz radio dead after reboot E-4210?

**A:** The radio failed calibration at boot. Reboot the access point. If E-4210 returns after two reboots, start an RMA.
```

Label: n
