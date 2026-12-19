# Rollback transcript

Generated 2026-12-19 03:11:13 UTC by `scripts/run_evidence.py`. The same long-running process serves every request: the version is read from `pipelines/ACTIVE` on each one, so no restart happens.

### start state

```
$ rag versions
v1  intact
* v2  intact
```

## 1. On v2

### l1 asks

```
$ rag ask "Customer's VX-100 is showing E-4021 on the WAN page. What does it mean and what do I do?" --role l1
[v2] status=answered outcome=answered confidence=medium (top=3.8553, cutoff=2.9702, scored_with=reranker) total=4430.5ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: haiku
 - E-4021 means the ISP did not answer the DHCP request, often because it remembers the MAC of the old router.  [WIKI-0002#000]
 - Check that the cable is in port 5 (labelled WAN).  [WIKI-0002#001]
 - Clone the MAC address of the previous router under WAN > MAC.  [WIKI-0002#001]
 - Run 'wan renew' from the CLI or press Renew on the WAN page.  [WIKI-0002#001]
 - Upgrading to 2.1 is also recommended, since E-4021 can appear without a real WAN fault in 2.0 and was fixed in 2.1.  [RN-VX100-2.0#000]
 - Back up the configuration before upgrading, and do not remove power during the upgrade.  [RN-VX100-2.0#000]
 sources: WIKI-0002#001, WIKI-0002#000, TKT-10180#000, TKT-10286#000, RN-VX100-2.0#000
```

### roll back to v1

```
$ rag rollback --to v1 --reason "demo: show retrieval change"
active: v2 -> v1 (manifest verified; audit line written)
```

## 2. Same question on v1 (live, no restart)

### l1 asks

```
$ rag ask "Customer's VX-100 is showing E-4021 on the WAN page. What does it mean and what do I do?" --role l1
[v1] status=partial outcome=answered confidence=low (top=0.8013, cutoff=0.78, scored_with=dense) total=7252.1ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: haiku
 - E-4021 means WAN DHCP lease timeout. Check that the cable is in port 5, which is labelled WAN.  [MAN-VX100-v2#007]
 - If the cable is correct, clone the MAC address of the previous router under WAN > MAC.  [MAN-VX100-v2#007]
 - Confirm and note the firmware version in the ticket before changing settings. Sources do not say which version the customer runs.  [WIKI-0020#001]
 - On release 2.0, E-4021 can appear without a real WAN fault, so the firmware version matters. The sources do not say whether the customer's unit is on 2.0 or on 2.1 or later.  [RN-VX100-2.0#000]
 ! CONFLICT: The 2.2 user guide gives E-4021 as a real WAN DHCP lease timeout with cable and MAC steps. The 2.0 release notes say E-4021 can appear without a real WAN fault and was fixed in 2.1. Both are dated 2025-06-10. Version 2.2 is newer than 2.0, so the guide is listed first, but the customer's firmware version decides which applies.  ['MAN-VX100-v2#007', 'RN-VX100-2.0#000']
 sources: WIKI-0020#001, WIKI-0003#001, WIKI-0001#001, MAN-VX100-v2#007, RN-VX100-2.0#000
```

### switch back

```
$ rag rollback --to v2 --reason "demo complete"
active: v1 -> v2 (manifest verified; audit line written)
```

### audit log

```
$ tail -3 pipelines/AUDIT.log
{"ts": "2026-12-19T03:11:13+00:00", "who": "operator", "from_": "v2", "to": "v2", "why": "evidence run: ensure v2"}
{"ts": "2026-12-19T03:11:18+00:00", "who": "operator", "from_": "v2", "to": "v1", "why": "demo: show retrieval change"}
{"ts": "2026-12-19T03:11:26+00:00", "who": "operator", "from_": "v1", "to": "v2", "why": "demo complete"}
```

## What changed

- v2 sources: `['WIKI-0002#001', 'WIKI-0002#000', 'TKT-10180#000', 'TKT-10286#000', 'RN-VX100-2.0#000']`
- v1 sources: `['WIKI-0020#001', 'WIKI-0003#001', 'WIKI-0001#001', 'MAN-VX100-v2#007', 'RN-VX100-2.0#000']`
- v1 rank of the page for the asked code (WIKI-0002): not in top 5; v2 rank: 1
- The question was chosen from logged v1/v2 differences to show the change (see results/v1_v2_dev_comparison.md for the aggregate).
