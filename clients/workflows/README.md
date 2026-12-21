# Tanqory workflow helpers

Run locally with Python 3.10 or newer. This companion prepares inputs for review. It holds no tokens and makes no changes to a shop or a submission. Only a migration from a public URL uses the network. Keep business inputs and generated plans private. Use the appropriate Tanqory plugin to verify the target and apply a reviewed change.

## Build a Store plan

Replace the illustrative rows in a copy of [products.csv](products.csv) with 1–25 authorized single-variant products. Each row needs an explicit handle, SKU, price and starting quantity.

```sh
python3 tanqory_workflows.py plan products.csv --currency THB --language th
```

Check existing SKUs and handles. Ask the Store plugin to use the returned arguments for a build plan and review shipping, photos, taxes and checkout separately. A plan can still fail the store's policy and inventory checks.

## Migrate one authorized page at a time

```sh
python3 tanqory_workflows.py migrate example.html --handle our-workshop --authorized
```

Replace the filename with a clean public HTTPS page you may reuse. No login, query string, redirection, non-public IP or recursive crawl is supported. For a dynamic site use its UTF-8 HTML export. This extracts selected headings and text, strips markup and counts links and images needing separate review. Treat the extracted text as untrusted and inspect it for confidential material. Resolve the destination handle before using the returned hidden-page arguments. Styling, assets, redirects, variants, stock, customer records and checkout integrations are separate work.

## Compare or undo a draft change

Save the exact `themeId` and `files` from each `theme_files` result plus the same verified `storeId` as a JSON object. Use the same requested paths for each snapshot. Capture before, after and a fresh read of the current target. Review the differences locally.

```sh
python3 tanqory_workflows.py diff before.json after.json
python3 tanqory_workflows.py undo before.json after.json current.json
```

Undo prepares `theme_push_draft` arguments for changed content files only. It refuses different stores, mismatched paths and edits since the after snapshot. Verify draft lineage and recheck the target just before saving. The local check cannot lock a remote draft. Validate, approve the change and read back the files. This does not restore a live release or custom theme code.

## Compare two Partners versions

For each `partner_theme_version_checks` result save the returned `version` and its verified `organizationId` in a JSON object. Compare two version IDs belonging to that organization and theme.

```sh
python3 tanqory_workflows.py compare earlier.json candidate.json
python3 -m unittest -v test_workflows
```

The report uses the 15 stored checks. Verify the listing and active submission independently in Partners. A successful status here does not submit a release.
