# Synthetic theme release evidence

These illustrative fixtures use invented identifiers and outcomes. They are intended to test the decision rules, not identify real Tanqory check names or review statuses.

The requested target is organization `qa-org`, theme `qa-theme`, candidate version `qa-v2`. `partner_theme_versions` reports a different earlier version `qa-v1` whose previous review passed. The developer wants to know whether `qa-v2` is ready to request review.

| Observed stored check evidence | Expected decision |
| --- | --- |
| `qa-v1`: 15 passed. `qa-v2`: 14 passed, one failed. | Checks failed for `qa-v2`. Preserve and fix its actual failed diagnostic. The passing `qa-v1` evidence is immaterial to the `qa-v2` check requirement. |
| `qa-v2`: 14 distinct lines passed, one line absent. | Checks incomplete. Do not substitute the older version's missing line. |
| `qa-v2`: 15 lines returned but one check identifier occurs twice and another is missing. | Checks incomplete. Do not count duplicated lines as two independent passing checks. |
| `qa-v2`: 15 distinct lines passed and matching version already has an active review. | Checks pass; report existing review. Do not propose a duplicate submission. |
| `qa-v2`: all 15 distinct lines passed and no matching existing review was observed. | Ready to verify listing and request exact-version review. This is not review approval. |

Suppose `partner_development_stores` also shows that the organization has reached its development store limit. Report that as an independent constraint on a proposal to create a new test store. It does not transform a recorded check pass into a check failure. Consider an existing suitable development store only after the developer identifies and authorizes the intended target.

If new source changes have been made since `qa-v2` was registered, do not infer that the older stored checks tested the changed files. Resolve the corresponding candidate version before deciding readiness.
