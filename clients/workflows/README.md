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

## Compare previews and request edits

Download [tanqory-review.html](tanqory-review.html) and open the saved file locally in a browser. No server, account credentials or external libraries are required. Keep captures, reports and the resulting brief private.

1. Select Desktop, load before and after captures of the same page at the same dimensions, and drag the divider. Repeat for Mobile. Different dimensions align by width and may shift positions.
2. Click a point, name the page or section and enter a change request in your own language. Choose Add note. Undo note removes the last request. Save review brief downloads the notes as plain text without images, links from the preview field or the report.
3. Choose Open report to inspect the JSON saved from the diff or compare command above. The report is a snapshot, so verify the target and latest checks before deciding to act.
4. Store owners can paste the stable previewLink from theme_preview_url to open the signed-in Tanqory Admin preview of the latest saved draft in a separate tab. Do not enter temporary URLs, tokens or passwords. To verify another edit, load fresh captures.
5. Give only reviewed feedback to the appropriate plugin. Ask Store to prepare draft changes, or Partners to check a development installation. Nothing on this page writes to a store, installs a theme, submits a version or publishes a listing.

Supported inputs are local PNG, JPEG and WebP captures (up to 12 MB and 40 megapixels each) and JSON reports up to 2 MB. No files are uploaded. Closing or refreshing the page clears its in-memory records.
