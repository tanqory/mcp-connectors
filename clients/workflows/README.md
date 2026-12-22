# Tanqory workflow helpers

Run locally with Python 3.10 or newer. Planning and comparison commands operate locally. The site crawler makes public HTTPS requests and the separate importer connects to one store over OAuth. Keep projects, plans, receipts and private inputs off public repositories.

## Move site content from a URL

Download the [workflow ZIP](https://github.com/tanqory/mcp-connectors/releases/download/workflows-v1.3.1/tanqory-workflows-1.3.1.zip), extract it and open a terminal inside that folder. Substitute your own authorized public HTTPS site and choose a new directory.

```sh
python3 tanqory_site.py https://example.org/ draft --authorized
```

- The crawler uses robots.txt, sitemaps and links from the same origin. The default limits are 250 page requests and 250 images. Set `--pages` and `--images` up to 5000 each, subject to a 200 MiB total budget. Choose `--under-path` to restrict pages to the starting path. URLs with query strings, account and checkout routes, external media and content requiring scripts need a separate review.
- Open **draft/index.html** locally. Click a heading, paragraph, link label or image description, edit and check Mobile and Desktop. Undo and Redo work within the session. Save an edited copy as **draft/site-edited.json** next to site.json and assets/. You can reopen that copy from the editor. The preview shows extracted content in a neutral layout.
- Review the original project in site.json, especially issues, queued pages, limitsReached, ignored links, missing images and navigation. Compare the URL list with your source export. pages.json is the initial text plan. The importer rebuilds the plan from the project you select. redirects.json maps original URLs to proposed /pages/ paths. A homepage is imported as a content page. Configure navigation, theme layout, redirects and DNS separately.
- Only continue after reviewing content and reuse rights. Replace my-shop below with your exact store handle. Use site.json if there were no edits.

```sh
python3 tanqory_import.py draft/site-edited.json --store my-shop --text-only
```

Use `--owned-images` in place of `--text-only` for images that you own. All referenced images need a local copy, alt text and a PNG, JPEG or WebP file within 3 MiB. Uploaded media can have a public URL even before pages go live. The importer requests read_products, read_content and write_content, plus write_themes for media. Check the requested store in your browser. Type the handle to approve that target and SAVE for each intended change. Enter stops before the next change.

Existing handles block creation. Each created page must be hidden. The importer checks the IDs and visibility again, and stores a local receipt keyed by project contents, target and media mode. Check the admin before retrying any uncertain write. Reuse the same project, mode, directory and receipt to resume verified work. Revoke Tanqory Site Import in account security when finished.

The final receipt includes menuPlan with proposed add_menu_links inputs grouped by menu and verified page ID. Review skipped URLs and duplicate destinations. Apply approved links through Store only after their pages are ready for public traffic.

Rebuild dynamic widgets, styling, forms and scripts separately. Use a verified catalog export for product and inventory data. Orders, accounts, credentials and payment data are outside this import.

## Revise imported pages

Store and Partners can use the same editor. For a Partners project, select the development store in the correct organization, then authorize that store separately. Keep the exact imported JSON and its receipt. Reopen that JSON in the editor, edit the text and select **Review edits → Save revision**. Put site-revised.json in the project folder. The Store comparison also accepts saved copies from the original editor.

Use your original media option and store handle. Substitute site.json if it was the original import.

```sh
python3 tanqory_revise.py draft/site-edited.json draft/site-revised.json --store my-shop --text-only
python3 tanqory_revise.py draft/site-edited.json draft/site-revised.json --store my-shop --text-only --apply
```

The first command requests read access only. The second checks the complete import receipt and hidden page IDs, compares the changed fields and asks for the store handle and SAVE on each page. It rechecks those fields after approval and verifies the result. The service does not provide an atomic edit lock. Avoid simultaneous edits. If interrupted, repeat with the same inputs to skip matching changes. After success the revised project has its own receipt for the next edit.

Revisions keep URLs, media inventory and navigation fixed. Uploaded images are reused. A published, missing, moved or conflicting page blocks the revision. For a body too long for the read tool to return in full, use the Admin editor. Title-only edits leave the current body in place. The helper cannot publish a page, create a second page or update the live theme.

## Edit a theme draft

In an MCP Apps client with tool access, request a home, cart or search screenshot of an AI draft. Choose **Edit live preview**, change text in a section card, review the diff and approve the draft save. Inspect the refreshed images. **Open full live editor** opens Studio on clients with link support. In Partners use **Development store themes** from the version checks, then select the installed draft in the authorized development store. Use a separate Store grant for its MCP tools.

For a browser outside the chat client, use the separate [Tanqory Draft Preview](PREVIEW.md) helper.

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
