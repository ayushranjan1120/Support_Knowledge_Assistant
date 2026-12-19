# Rate 10 drafts (simulated agent review)

Imagine you are the L1/L2 agent about to send this to a customer. For each draft write `accept` (send as is), `edit` (needs a fix first) or `reject` (do not use) after `Rating:`.
You only see the draft and the question, not the answer key. Tell me when done.

## 1. Question (role l1): Atlas NAS is showing E-6001. Is the customer's data safe?

- Identify the failed disk (amber LED) under Storage > Disks and replace it with a disk of equal or larger size.  `[WIKI-0012#000]`
- The rebuild starts automatically and the NAS should not be powered off while it runs.  `[WIKI-0012#000]`
- A prior resolution for E-6001 on version 3.0 and 3.1 was replacing the amber disk, with the rebuild taking about 9 hours.  `[TKT-10322#000]`
- If the fault comes back after the fix, collect the support log before escalating.  `[WIKI-0012#001]`

Rating: edit

## 2. Question (role l1): VX-300-W6E, 5 GHz radio dead after reboot, error E-4210.

- For error E-4210 (radio calibration failure), reboot the access point first.  `[MAN-VX300#004]`
- If E-4210 returns after two reboots, start an RMA.  `[MAN-VX300#004]`
- The radio failed calibration at boot, which is the cause of E-4210.  `[WIKI-0006#000]`

Rating: accept

## 3. Question (role l2): Atlas E-6040 after a power cut. How do I check the volume?

- Boot the Atlas NAS-4 into recovery mode, then run the nas-cli check on the volume, read-only first.  `[MAN-ATLAS-SVC#006]`
- Collect the journal logs with nas-cli before starting the check (L2 guidance).  `[WIKI-0026#000]`
- Confirm a backup of critical shares exists before any repair.  `[WIKI-0026#000]`
- Earlier tickets with the same E-6040 symptom were resolved by a read-only check followed by a repair, after which the volume mounted.  `[TKT-10292#000]`
- Before escalating, confirm the firmware version, note it in the ticket, and record the exact error code and time.  `[WIKI-0026#001]`

Rating: accept

## 4. Question (role l1): 6 GHz isn't showing up on one of the new access points.

- Open System > Regulatory and choose the country on the access point.  `[MAN-VX300#003]`
- Reboot the access point after setting the country code.  `[MAN-VX300#003]`
- The 6 GHz radio stays disabled until a country code is set.  `[MAN-VX300#003]`
- If 6 GHz returns after the fix, collect the support log before escalating.  `[WIKI-0009#000]`

Rating: accept

## 5. Question (role l1): What snapshot schedule does an Atlas NAS use by default, and where do I change it?

- The default snapshot schedule on Atlas NAS-4 version 3.0 is nightly at 02:00, keeping 14 snapshots.  `[RN-ATLAS-3.0#000]`
- The sources do not describe where or how to change the snapshot schedule.  `[RN-ATLAS-3.0#000]`

Rating: accept

## 6. Question (role l1): How often does a Pulse-5 battery need replacing?

- The newest official source, the Pulse-5 User Guide v2.1 (2025-01-20), says to replace the battery every 3 years.  `[MAN-PULSE5#003]`
- Replace the battery sooner than the interval if the self-test reports E-5001.  `[MAN-PULSE5#003]`
- Check the install date on the battery label to see how old the battery is.  `[MAN-PULSE5#003]`
- Power the unit down and disconnect it from mains before opening the battery bay.  `[MAN-PULSE5#003]`
- An older wiki article (2024-08-14) gives a different interval of 5 years, which is superseded by the v2.1 guide.  `[WIKI-0010#000]`
- CONFLICT FLAGGED: The wiki article (dated 2024-08-14) states a 5-year battery replacement interval, while the newer User Guide v2.1 (dated 2025-01-20) states 3 years. Lead with the newer manual value of 3 years; the wiki article appears outdated and may need correcting.

Rating: edit

## 7. Question (role l1): Rebuild is stuck on an Atlas after a disk swap. What command forces it?

- On firmware 3.1, the --force option no longer exists; the fix used for a stalled rebuild was --resume (nas-cli rebuild --resume).  `[TKT-10328#000]`
- A customer on 3.1 with a stalled rebuild was resolved the same way: --resume instead of --force.  `[TKT-10131#000]`
- Release notes 3.0 list a rare rebuild stall after a disk swap and say to restart the rebuild from the CLI.  `[RN-ATLAS-3.0#000]`
- The older wiki procedure says to start the rebuild with nas-cli rebuild --force and check progress with nas-cli status; this applies to earlier firmware.  `[WIKI-0013#000]`
- Do not power the NAS off while the rebuild runs.  `[WIKI-0012#000]`
- CONFLICT FLAGGED: The wiki (2025-02-10) gives 'nas-cli rebuild --force', but tickets from 2026 for firmware 3.1 say --force no longer exists and --resume was used instead. Check the unit's firmware version first; on 3.1 use --resume.

Rating: edit

## 8. Question (role l1): Customer's VX-100 is showing E-4021 on the WAN page. What does it mean and what do I do?

- E-4021 means the ISP did not answer the DHCP request, often because it remembers the MAC of the old router.  `[WIKI-0002#000]`
- Check that the cable is in port 5 (labelled WAN).  `[WIKI-0002#001]`
- Clone the MAC address of the previous router under WAN > MAC.  `[WIKI-0002#001]`
- Run 'wan renew' from the CLI or press Renew on the WAN page.  `[WIKI-0002#001]`
- Upgrading to firmware 2.1 is also recommended, since E-4021 can appear without a real WAN fault in 2.0 and this was fixed in 2.1.  `[RN-VX100-2.0#000]`
- Back up the configuration before upgrading, and do not remove power during the upgrade.  `[RN-VX100-2.0#000]`

Rating: accept

## 9. Question (role l1): E-4012 on a VX-100-E, what's the fix?

- Open WAN > PPPoE and re-enter the ISP username and password, noting the password is case sensitive.  `[WIKI-0001#000]`
- Set the MTU to 1492.  `[WIKI-0001#000]`
- Power the ISP modem off for 30 seconds, then on again.  `[WIKI-0001#000]`
- A recent ticket on VX-100 firmware 2.2 reports the link came up after re-entering the PPPoE password and setting MTU to 1492.  `[TKT-10110#000]`
- Confirm the firmware version and note it in the ticket, and record the exact error code and time it happened.  `[WIKI-0001#001]`

Rating: accept

## 10. Question (role l1): Switch is throwing E-4130 on a 48P. How much PoE can it actually deliver?

- The VX-200 48P PoE budget is 740 W; exceeding it, or one device drawing over 30 W, triggers E-4130.  `[WIKI-0005#000]`
- Check the total PoE draw under PoE > Status to confirm the overload.  `[MAN-VX200#006]`
- Set lower priority on non-critical ports to reduce the draw.  `[MAN-VX200#006]`
- Moving high-power devices to a second switch has resolved this before, by moving 6 cameras to get under the 740 W budget.  `[TKT-10098#000]`

Rating: accept
