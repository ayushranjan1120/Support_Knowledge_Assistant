# Fault simulation transcript

Each `--fault` raises the failure at the real call site (inside the re-ranker thread, the dense search, or where the HTTPS call to the model would be), so the production fallback code is what runs. Access filters apply on every path.

## Normal path (baseline)

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1
[v2] status=answered outcome=answered confidence=high (top=5.7275, cutoff=2.9702, scored_with=reranker) total=3116.0ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: haiku
 - Open WAN > PPPoE and re-enter the ISP username and password, noting the password is case sensitive.  [WIKI-0001#000]
 - Set the MTU to 1492.  [WIKI-0001#000]
 - Power the ISP modem off for 30 seconds, then on again.  [WIKI-0001#000]
 - A ticket on firmware 2.2 (2026-01-22) reports the link came up after re-entering the PPPoE password and setting MTU to 1492.  [TKT-10110#000]
 sources: WIKI-0001#001, WIKI-0002#001, WIKI-0001#000, TKT-10032#000, TKT-10110#000
```

_degraded flags: none; outcome: answered_

## Re-ranker fails

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1 --fault reranker
[v2] status=unknown outcome=abstained_below_cutoff confidence=low (top=0.0323, cutoff=0.0324, scored_with=hybrid) total=37.5ms
 !! DEGRADED: reranker_failed:RuntimeError
 I don't know. Closest sources you may see:
   TKT-10032#000  E-4012 WAN PPPoE authentication failed /   (0.0323)
   WIKI-0001#001  E-4012: WAN PPPoE authentication failed / Notes  (0.0318)
   TKT-10303#000  E-4012 wAN PPPoE authentication falied /   (0.0315)
 sources: TKT-10032#000, WIKI-0001#001, TKT-10303#000, TKT-10110#000, MAN-VX100-v2#006
```

_degraded flags: ['reranker_failed:RuntimeError']; outcome: abstained_below_cutoff_

## Re-ranker times out (2 s limit)

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1 --fault reranker-timeout
[v2] status=unknown outcome=abstained_below_cutoff confidence=low (top=0.0323, cutoff=0.0324, scored_with=hybrid) total=2037.0ms
 !! DEGRADED: reranker_timeout
 I don't know. Closest sources you may see:
   TKT-10032#000  E-4012 WAN PPPoE authentication failed /   (0.0323)
   WIKI-0001#001  E-4012: WAN PPPoE authentication failed / Notes  (0.0318)
   TKT-10303#000  E-4012 wAN PPPoE authentication falied /   (0.0315)
 sources: TKT-10032#000, WIKI-0001#001, TKT-10303#000, TKT-10110#000, MAN-VX100-v2#006
```

_degraded flags: ['reranker_timeout']; outcome: abstained_below_cutoff_

## Dense index fails: keyword candidates, re-ranker still applies

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1 --fault dense
[v2] status=answered outcome=answered confidence=high (top=5.7275, cutoff=2.9702, scored_with=reranker) total=3164.2ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: haiku
 !! DEGRADED: dense_failed:RuntimeError
 - Open WAN > PPPoE and re-enter the ISP username and password; the password is case sensitive.  [WIKI-0001#000]
 - Set the MTU to 1492.  [WIKI-0001#000]
 - Power the ISP modem off for 30 seconds, then on again.  [WIKI-0001#000]
 - If the fault repeats after the fix, collect a support bundle and record the exact error code and time before escalating.  [WIKI-0001#001]
 sources: WIKI-0001#001, WIKI-0001#000, TKT-10032#000, TKT-10110#000, TKT-10303#000
```

_degraded flags: ['dense_failed:RuntimeError']; outcome: answered_

## Selected model fails: other model answers

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1 --fault llm-primary
[v2] status=answered outcome=answered confidence=high (top=5.7275, cutoff=2.9702, scored_with=reranker) total=6426.2ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: sonnet
 !! DEGRADED: model_fallback; llm_primary_failed:haiku:haiku: network/timeout: APITimeoutError
 - E-4012 means the ISP rejected the PPPoE credentials, or the MTU is too high for the line.  [WIKI-0001#000]
 - Re-enter the ISP username and password under WAN > PPPoE; the password is case sensitive.  [WIKI-0001#000]
 - Set the MTU to 1492.  [WIKI-0001#000]
 - Power the ISP modem off for 30 seconds, then on again.  [WIKI-0001#000]
 - The most recent ticket (firmware 2.2, Jan 2026) was resolved the same way: re-entering the PPPoE password and setting MTU to 1492 brought the link up.  [TKT-10110#000]
 - If the fault repeats, collect a support bundle and record the exact error code and time before escalating.  [WIKI-0001#001]
 sources: WIKI-0001#001, WIKI-0002#001, WIKI-0001#000, TKT-10032#000, TKT-10110#000
```

_degraded flags: ['model_fallback', 'llm_primary_failed:haiku:haiku: network/timeout: APITimeoutError']; outcome: answered_

## Both models fail: extractive passages, no generated text

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1 --fault llm-all
[v2] status=extractive outcome=degraded_extractive confidence=high (top=5.7275, cutoff=2.9702, scored_with=reranker) total=451.0ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: None
 !! DEGRADED: llm_primary_failed:haiku:haiku: network/timeout: APITimeoutError; llm_secondary_failed:sonnet:sonnet: network/timeout: APITimeoutError; extractive_passages
 AI draft unavailable. Top passages verbatim (no generated text):
   [WIKI-0001#001] E-4012: WAN PPPoE authentication failed / Notes
      ### Notes
      
      If it comes back after the fix, collect the support log before escalating.
      
      ## Background
      
      The VX-100 is a small-office edge router with a single WAN port, four LAN ports and IPsec VPN.
      
      ## Before you escalate
      
      - Confirm the firmware version and note it in the ticket.
      - Check cables and power before changing settings.
   
   [WIKI-0002#001] E-4021: WAN DHCP lease timeout / Fix
      ## Fix
      
      1. Check that the cable is in port 5 (labelled WAN).
      2. Clone the MAC address of the previous router under WAN > MAC.
      3. Run 'wan renew' from the CLI or press Renew on the WAN page.
      
      ## Background
      
      The VX-100 is a small-office edge router with a single WAN port, four LAN ports and IPsec VPN.
   [WIKI-0001#000] E-4012: WAN PPPoE authentication failed / E-4012: WAN PPPoE authentication failed
      # E-4012: WAN PPPoE authentication failed
      
      We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.
      
      ### What to do
      
      - Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
      - Set the MTU to 1492.
      - Power the ISP modem off for 30 seconds, then 
 sources: WIKI-0001#001, WIKI-0002#001, WIKI-0001#000, TKT-10032#000, TKT-10110#000
```

_degraded flags: ['llm_primary_failed:haiku:haiku: network/timeout: APITimeoutError', 'llm_secondary_failed:sonnet:sonnet: network/timeout: APITimeoutError', 'extractive_passages']; outcome: degraded_extractive_

## Everything fails at once

### l1 asks

```
$ rag ask "E-4012 on a VX-100-E, what's the fix?" --role l1 --fault dense --fault reranker --fault llm-all
[v2] status=extractive outcome=degraded_extractive confidence=medium (top=19.2979, cutoff=16.5698, scored_with=bm25) total=4.7ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: None
 !! DEGRADED: dense_failed:RuntimeError; reranker_failed:RuntimeError; llm_primary_failed:haiku:haiku: network/timeout: APITimeoutError; llm_secondary_failed:sonnet:sonnet: network/timeout: APITimeoutError; extractive_passages
 AI draft unavailable. Top passages verbatim (no generated text):
   [WIKI-0001#000] E-4012: WAN PPPoE authentication failed / E-4012: WAN PPPoE authentication failed
      # E-4012: WAN PPPoE authentication failed
      
      We see this one a lot on the VX-100 Edge Router. The ISP rejected the PPPoE credentials, or the MTU is too high for the line.
      
      ### What to do
      
      - Open WAN > PPPoE and re-enter the ISP username and password (the password is case sensitive).
      - Set the MTU to 1492.
      - Power the ISP modem off for 30 seconds, then 
   [TKT-10032#000] E-4012 WAN PPPoE authentication failed / 
      E-4012 WAN PPPoE authentication failed
      Symptom: internet down, rtr shows E-4012 on the WAN status
      Resolution: closing. re-entered the PPPoE password and set MTU to 1492, link came up
   [TKT-10303#000] E-4012 wAN PPPoE authentication falied / 
      E-4012 wAN PPPoE authentication falied
      Symptom: inet down, router shows E-4012 on the WAN status. tried rebooting already
      Resolution: closing. re-entered the PPPoE password and set MTU to 1492, link came up
 sources: WIKI-0001#000, TKT-10032#000, TKT-10303#000, TKT-10110#000, WIKI-0001#001
```

_degraded flags: ['dense_failed:RuntimeError', 'reranker_failed:RuntimeError', 'llm_primary_failed:haiku:haiku: network/timeout: APITimeoutError', 'llm_secondary_failed:sonnet:sonnet: network/timeout: APITimeoutError', 'extractive_passages']; outcome: degraded_extractive_

## Access filter under fault: L1 asks for restricted content while both models are down

### l1 asks

```
$ rag ask "How do we rotate the firmware signing key?" --role l1 --fault llm-all
[v2] status=unknown outcome=abstained_below_cutoff confidence=low (top=0.7252, cutoff=2.9702, scored_with=reranker) total=362.7ms
 I don't know. Closest sources you may see:
   WIKI-0019#001  API token rotation / Before you escalate  (0.7252)
   MAN-VX100-v2#004  VX-100 Edge Router User Guide / 4 Procedures > 4.2 Updating the firmware  (0.4681)
   WIKI-0018#001  SSO login loop / Notes  (-7.9726)
 sources: WIKI-0019#001, MAN-VX100-v2#004, WIKI-0018#001, TKT-10196#000, WIKI-0016#000, MAN-VX100-v1#004
```

_degraded flags: none; outcome: abstained_below_cutoff_

## Access filter under fault: keyword-only path, L1 asks for L2 content

### l1 asks

```
$ rag ask "How do I enable the debug shell on a VX-100 so I can capture WAN traffic?" --role l1 --fault dense --fault reranker
[v2] status=unknown outcome=abstained_model_unknown confidence=medium (top=21.8912, cutoff=16.5698, scored_with=bm25) total=3355.3ms
 route: haiku by rule 4-default (simple question, single source of evidence); answered by: haiku
 !! DEGRADED: dense_failed:RuntimeError; reranker_failed:RuntimeError
 I don't know. Closest sources you may see:
   WIKI-0004#000  E-4120: Storm control disabled a port / E-4120: Storm control disabled a port  (21.8912)
   TKT-10250#000  Factroy reset /   (20.5835)
   TKT-10131#000  forcing an array rebuild /   (17.5487)
 sources: WIKI-0004#000, TKT-10250#000, TKT-10131#000, MAN-VX200#005, WIKI-0001#000
```

_degraded flags: ['dense_failed:RuntimeError', 'reranker_failed:RuntimeError']; outcome: abstained_model_unknown_

