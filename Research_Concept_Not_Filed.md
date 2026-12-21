# Research Concept – Not Filed

## Rechecking AI decisions when evidence changes

**Prashant Agrawal · December 2026**  
AI-assisted design proposal. No patent application has been filed for this concept. The example is fictional. No prototype or measured results are presented.

An audit agent searches for an approval and finds nothing. A reviewer agrees to request supporting documents. Before the request goes out, a delayed import brings in the missing approval. Which parts of the review should run again?

Tracking only the records returned by the original search misses this change. The search returned no rows, so there was no approval record to track.

### A worked example

| Event | Evidence available | Proposed system response |
| --- | --- | --- |
| 14 May, 10:00 UTC | Order 1842 exceeds the policy threshold. No earlier finance approval appears in the register. | Record the search criteria and propose a request for evidence. |
| 14 May, 10:05 UTC | A reviewer accepts the proposed request. | Bind the decision to the evidence version the reviewer saw. |
| 14 May, 10:07 UTC | A delayed import adds an approval signed on 13 May. | Pause the pending request and rerun the approval check for order 1842. |
| After revalidation | The approval matches the order, amount and authorized signer. | Withdraw the obsolete request and show the revised finding to the reviewer. |

### How the agents coordinate

1. **Record the search.** The approval agent stores the engagement, order ID, required role, time cutoff and last source sequence checked. It preserves this record even when nothing matches.
2. **Identify affected checks.** An event processor compares incoming records with the saved criteria. For a correction, it checks both the previous and new values so a record moved between orders triggers both reviews.
3. **Recompute selectively.** A coordinator marks the affected finding stale. It reruns only the checks that depend on changed evidence and reuses unaffected results while their inputs remain valid.
4. **Check before dispatch.** The coordinator compares the reviewed version with the current version in the same transaction that queues the action. A worker checks again before delivery. A changed action requires fresh review.

### Limits and test plan

A missing source event can leave a decision stale. If the event sequence has a gap, pause affected actions until the system reconciles the missing interval. A final check alone cannot eliminate a race with an external service. For sensitive actions, require the receiving service to check the version or route the case to a human.

Compare the proposed approach with full recomputation and with tracking returned records alone. Replay late arrivals, duplicate events, deletions and records moved between orders. At each source checkpoint, compare decisions with a fresh calculation. Measure missed changes, unnecessary reruns, delayed actions and storage cost.

The key test is whether the system can stop the obsolete request for order 1842 while leaving an unrelated order untouched.
