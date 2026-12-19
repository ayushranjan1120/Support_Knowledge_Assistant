# Router transcript

Rules (first match wins): 1 high risk -> sonnet; 2 conflict among sources -> sonnet; 3 two or more separate sub-questions -> sonnet; 4 otherwise haiku. Cost ceiling: past the daily limit, rule 3 switches to haiku; rules 1 and 2 never downgrade.

## Simple question -> rule 4

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1
[v2] status=answered outcome=answered confidence=high (top=5.7275, cutoff=2.9702, scored_with=reranker) total=3654.6ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: haiku
 - Open WAN > PPPoE and re-enter the ISP username and password; the password is case sensitive.  [WIKI-0001#000]
 - Set the MTU to 1492.  [WIKI-0001#000]
 - Power the ISP modem off for 30 seconds, then on again.  [WIKI-0001#000]
 - A recent ticket on firmware 2.2 closed by re-entering the PPPoE password and setting MTU to 1492, and the link came up.  [TKT-10110#000]
 sources: WIKI-0001#001, WIKI-0002#001, WIKI-0001#000, TKT-10032#000, TKT-10110#000
```

## High risk (firmware flashing) -> rule 1

### l1 asks

```
$ rag ask "How do I update firmware on a stack of three VX-200s, and how long will the customer be offline?" --role l1
[v2] status=answered outcome=answered confidence=medium (top=4.1193, cutoff=2.9702, scored_with=reranker) total=3850.9ms
 route: sonnet by rule 1-high-risk (firmware flashing); answered by: sonnet
 - Upload the firmware image in the switch UI under System > Firmware.  [MAN-VX200#004]
 - Then select Install; stack members are upgraded one at a time, not all at once.  [MAN-VX200#004]
 - Expect about 4 minutes of downtime per stack member, so roughly 12 minutes total across three switches if each is down for its own 4 minutes.  [MAN-VX200#004]
 - A prior ticket for a stacked VX-200 upgrade confirms the same 4 minutes per member and notes it was done in a maintenance window.  [TKT-10201#000]
 - Back up the configuration before making any change, such as a firmware upgrade.  [MAN-VX200#011]
 sources: MAN-VX200#004, TKT-10127#000, TKT-10201#000, MAN-VX200#011, MAN-VX100-v2#013, MAN-VX100-v1#010
```

## Conflicting versions -> rule 2

### l1 asks

```
$ rag ask "What's the factory reset procedure for the VX-100? The customer is on 2.2." --role l1
[v2] status=answered outcome=answered confidence=high (top=5.2955, cutoff=2.9702, scored_with=reranker) total=5024.8ms
 route: sonnet by rule 2-conflict (1 supersedes pair(s) in context, e.g. MAN-VX100-v2#003 vs MAN-VX100-v1#003); answered by: sonnet
 - Step 1: Power on the router and wait for the PWR LED to turn solid green.  [MAN-VX100-v2#003]
 - Step 2: Hold the RESET button for 15 seconds until the PWR LED blinks white.  [MAN-VX100-v2#003]
 - Step 3: Release the button and wait 2 minutes for the reboot.  [MAN-VX100-v2#003]
 - Release notes confirm the hold time changed from 10 to 15 seconds as of version 2.0, so the 15-second procedure applies to a customer on 2.2.  [RN-VX100-2.0#000]
 - Recent tickets show the same 15-second procedure resolved a forgotten admin password, with the LED blinking white and the unit reset to defaults.  [TKT-10115#000]
 ! CONFLICT: The older v1.4 manual says to hold RESET for 10 seconds until the LED blinks amber, while the newer v2.2 manual says 15 seconds until it blinks white. The release notes confirm the change in 2.0, so for a customer on 2.2 use the 15-second/white-LED procedure and ignore the 1.4 manual.  ['MAN-VX100-v2#003', 'MAN-VX100-v1#003', 'RN-VX100-2.0#000']
 sources: MAN-VX100-v2#003, TKT-10086#000, MAN-VX100-v1#003, TKT-10115#000, RN-VX100-2.0#000
```

## Two separate questions -> rule 3

### l1 asks

```
$ rag ask "Why is a VX-200 port disabled with E-4120? How do I turn it back on?" --role l1
[v2] status=answered outcome=answered confidence=high (top=5.8835, cutoff=2.9702, scored_with=reranker) total=4435.9ms
 route: sonnet by rule 3-complex (2 separate sub-questions); answered by: sonnet
 - E-4120 means broadcast traffic crossed the storm-control threshold (default 5 percent), so the switch disabled the port.  [WIKI-0004#000]
 - First find the source of the broadcast traffic; it is usually a loop or a faulty NIC.  [WIKI-0004#000]
 - Re-enable the port from the CLI with 'port enable <n>' once the cause is fixed.  [WIKI-0004#000]
 - If the broadcast traffic is expected, raise the threshold under Security > Storm Control.  [WIKI-0004#000]
 - In past tickets the cause was a looped patch cable; removing it and re-enabling the port resolved the issue.  [TKT-10085#000]
 - If the fault returns after the fix, collect the support log before escalating.  [WIKI-0004#001]
 sources: WIKI-0004#001, WIKI-0004#000, TKT-10085#000, MAN-VX200#005, TKT-10023#000
```

## Cost ceiling: same two-part question with the daily limit at $0 -> rule 3 downgraded

### l1 asks

```
$ rag ask "Why is a VX-200 port disabled with E-4120? How do I turn it back on?" --role l1
[v2] status=answered outcome=answered confidence=high (top=5.8835, cutoff=2.9702, scored_with=reranker) total=2833.0ms
 route: haiku by rule 3-complex-cost-ceiling (2 separate sub-questions, but today's spend $0.040 >= limit $0.00: downgraded); answered by: haiku
 - E-4120 means broadcast traffic crossed the storm-control threshold (default 5 percent), so the port was disabled.  [WIKI-0004#000]
 - Find the source of the broadcast traffic, which is usually a loop or a faulty NIC.  [MAN-VX200#005]
 - Re-enable the port with 'port enable <n>' after the source is fixed.  [MAN-VX200#005]
 - If the broadcast traffic is expected, the threshold can be raised under Security > Storm Control.  [WIKI-0004#000]
 - In a past resolved case on firmware 1.4, a looped patch cable was found, removed, and the port re-enabled.  [TKT-10085#000]
 sources: WIKI-0004#001, WIKI-0004#000, TKT-10085#000, MAN-VX200#005, TKT-10023#000
```

## Cost ceiling: a high-risk question is NOT downgraded

### l1 asks

```
$ rag ask "How do I update firmware on a stack of three VX-200s, and how long will the customer be offline?" --role l1
[v2] status=answered outcome=answered confidence=medium (top=4.1193, cutoff=2.9702, scored_with=reranker) total=5094.2ms
 route: sonnet by rule 1-high-risk (firmware flashing); answered by: sonnet
 - Upload the firmware image in the switch UI under System > Firmware.  [MAN-VX200#004]
 - Then select Install; the stack members upgrade one at a time, not all at once.  [MAN-VX200#004]
 - Expect about 4 minutes of downtime for each stack member, so roughly 12 minutes in total across three members if the downtime is sequential (the total is inferred, not stated in the sources).  [MAN-VX200#004]
 - A previous ticket for a stack resolved this by doing the upgrade in a maintenance window, at 4 minutes per member.  [TKT-10201#000]
 - Back up the configuration before making any change, which includes a firmware upgrade.  [MAN-VX200#011]
 sources: MAN-VX200#004, TKT-10127#000, TKT-10201#000, MAN-VX200#011, MAN-VX100-v2#013, MAN-VX100-v1#010
```

