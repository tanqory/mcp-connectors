---
name: tanqory-theme-review-readiness
description: Assess the exact Tanqory partner theme version for review readiness. Use before requesting theme review, triaging failed validation lines, choosing a suitable development store, or explaining release blockers without changing a theme or submission.
---

# Assess theme review readiness

A Tanqory theme can have multiple versions, each with stored validation results. Use the Partners connector to produce an evidence-based release decision for the exact proposed version. The [Tanqory tool reference](https://docs.tanqory.com/connectors/tools/) documents the nine Partners tools and their approval requirements. This skill reads data and provides a review plan.

## 1. Pin the release target

1. Establish the intended partner organization, theme and candidate version from the developer's request, release notes or local repository metadata. A local Git tag or commit is not automatically a Tanqory version identifier. Keep these references separate unless the user or observed records identify their relationship.
2. Call `partner_organizations`. Match the intended organization and record the returned identifier and role. Partners OAuth can expose multiple organizations. Ask the user to select an organization if the target is ambiguous. Do not inspect unrelated organizations.
3. Call `partner_theme_list` for the selected organization. Find the requested theme, retain its identifier, latest version and review information when present. Do not infer that the latest version is the requested candidate or that the review of another version applies to this one.
4. Call `partner_theme_versions` for the identified theme. Resolve the candidate version to the returned version identifier and record its status. If several versions match the developer's description, ask for the exact version. Report the selected organization/theme/version before proceeding.

The Partners tools use the `partners` scope and role-based organization authorization. If any required read is denied, report the access blocker or ask the user to select an appropriately authorized organization. Do not expand access silently.

## 2. Review the stored checks

Call `partner_theme_version_checks` for the pinned version, using the arguments exposed by the tool. Verify the response relates to that exact version. This call reads existing results; it does not start validation or change the theme. Tanqory reports 15 check lines and identifies what to fix for a failing line. Retain each reported check name or identifier, its status and failure details. Record the installation evidence for the version when returned.

Count check lines and outcomes from the response. Do not invent the omitted names or interpret ambiguous statuses as passing. Treat repeated check identities, missing lines, a running result or an unknown outcome as incomplete evidence. Never borrow passing checks from another version. If output is large, summarize the failing checks and include the exact count of observed passing, failing and unresolved lines.

When the developer provides a local theme workspace, connect each failed line to the returned file path or specific diagnostic. Inspect the relevant source file if it is present, group related failures and propose the smallest evidence-supported fix. Preserve unrecognized diagnostic codes and do not guess their meanings. Repeating a read of existing checks will not rerun validation for changed code.

## 3. Distinguish review eligibility from validation

| Observed state for the selected version | Decision |
| --- | --- |
| Exact review candidate cannot be identified, or a required read is denied | Blocked. Resolve selection or authorization first. |
| A failed line is present | Checks failed. Record the returned diagnostic and fix plan. |
| Fewer than 15 distinct check results, running results, or any unknown outcomes | Checks incomplete. Obtain the complete stored results for this version. |
| All 15 distinct check lines pass, but the matching version is already submitted or under review | Checks pass. Report its actual review state and avoid proposing a duplicate submission. |
| All 15 distinct check lines pass and no existing review is identified for the matching version | Checks pass. The version meets the documented check requirement to request review. Verify the listing, the actor's authorization and the exact submission proposal separately. |
| Another version passed all checks or was approved | Retain that version's facts separately. They confer no approval on this version. |

Passing checks does not imply review approval. The `partner_theme_submit` tool submits the selected passing version with its listing as it is at that time. If the listing details cannot be read with the current tools, mark listing review as a separate developer task rather than asserting that the listing is complete.

## 4. Plan a development-store check when needed

If the candidate needs fresh validation or a draft test installation, call `partner_development_stores` for the selected organization. Record the available development stores, their observed capacity and the documented limit when available. Confirm the target is a development store in the selected organization and whether the intended test requires a particular sample dataset. Distinguish a development store capacity blocker from a failed theme check.

For a subsequent authorized action, `partner_theme_install` builds the version in the sandbox, runs checks and installs it as a draft in the selected development store. `partner_development_store_create` creates a development store with an optional sample set. Both require approval. A developer may instead decide to fix the source or wait for a suitable existing store. This skill produces the proposed store/version/test combination, without calling a write tool. Do not install a version, submit it, withdraw it, or create a development store within the readiness assessment. A separate explicit request and the server's confirmation flow are required for any such operation. A submission and an installation are separate actions.

## 5. Report the release decision

Include the selected organization, theme and version identifiers, the local release reference if supplied, timestamp, the version's observed status, the check outcome counts, failing or unresolved diagnostics, observed installation and development-store readiness when requested. Include the review decision from the table, actions and owner decisions still required. Use links or paths only where evidence provides them and omit private credentials, OAuth tokens and unrelated organization data.

Review [the synthetic release examples](references/release-example.md) to test version matching and the 15-check gate. They show how to separate failed, incomplete and review-ready evidence. These examples are not real theme results.
