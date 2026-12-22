# Tanqory Store

This plugin connects Claude to one Tanqory store through the Tanqory Store MCP server declared in this package. Select the shop at sign-in and review the permissions. The available tools depend on the access you grant. A read-only connection can inspect permitted records, including products, stock, themes or order information, and return the requested data to Claude.

## What the server can do with your approval

- **Publish and change what customers see.** `theme_publish` makes a draft the live storefront. `save_products`, `create_page`, `update_page`, `create_article` and `update_article` can make products, pages or posts public or hide them. `build_store` can add products, collections, pages, posts, policies and menu links from a single approved plan.
- **Remove content.** `remove_product_images` removes images from a product. Edits can replace previously saved text, settings, theme files and shipping rates. Review which items will disappear before approving a change.
- **Change access.** `set_store_password` turns storefront password protection off or on. Turning it off lets the public enter the store. `create_store` can open a new store in the signed-in account.
- **Send order information and test payments.** `set_payment_test_mode` enables test checkout. `run_test_order` places a test order and can send a confirmation email to the test recipient. Test payments move no real money. Check the recipient and payment mode first.
- **Change prices, stock and checkout.** The server can update product prices and inventory, create discounts, set tax defaults and replace shipping rates. Those changes can affect real purchases.
- **Save drafts and upload media.** `theme_push_draft` writes theme files. `theme_upload_asset` adds files to the store. Uploaded files can have public URLs. Custom theme builds and sample tests run in Tanqory's sandbox. Some AI features may consume credits.

Inspect the shop, affected records and proposed changes before confirming. One approval can cover multiple items in a plan. Preview a draft before publishing it. If a request times out, check the saved state before trying again.
