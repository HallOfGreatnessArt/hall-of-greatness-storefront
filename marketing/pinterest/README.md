# HALL OF GREATNESS — Pinterest Business Launch

## Purpose
Use Pinterest as an evergreen discovery and referral channel for original digital art, printable wall art, ebooks, and educational products. Pinterest is the discovery layer; the existing storefront and Gumroad remain the product and checkout destinations.

## Safety and scope
- Do not change product names, prices, files, images, Gumroad URLs, storefront layout, header, or production deployment as part of this initiative.
- Do not publish credentials, Pinterest access tokens, app secrets, customer data, or private account information in this repository.
- All website code changes require a dedicated branch, review, tests, and explicit approval before merge/deploy.
- Do not assume Pinterest shopping/catalog eligibility for downloadable digital goods. Verify current merchant eligibility and product policies before attempting a catalog feed or shopping ads.
- Never buy followers, automate engagement, duplicate Pins at scale, or use misleading product imagery.

## Existing Pinterest Business account — use, do not duplicate
The owner has confirmed an existing Pinterest Business account and supplied a shortened profile URL: https://pin.it/5pl2p58sr. Treat this account as the primary brand account. Do not create a second account.

First verify that the owner can sign in and administer the account, then inspect the existing profile, boards, Pins, followers, website claim, and analytics. Preserve useful existing content and history; recommend edits before making changes. The shortened URL could not be inspected by the assistant, so request the full pinterest.com profile URL or a profile screenshot for the audit.

If the owner later confirms the account is inaccessible or unsuitable, discuss recovery or migration before creating anything new.

Use the following proposed identity settings, subject to reviewing the existing profile and username availability:
- Display name: HALL OF GREATNESS
- Suggested username: hallofgreatnessart (availability must be checked in Pinterest)
- Website: https://hallofgreatnessart.github.io/hall-of-greatness-storefront/
- Business description: Original printable fine art, thoughtful home decor, and practical digital learning resources.
- Initial advertising choice: No paid ads until organic content and conversion tracking are validated.

If a matching business account already exists, do not create a duplicate; sign in and verify ownership first.

## Profile and boards
Suggested profile bio:
"Discover original printable art, meaningful wall decor, and practical digital learning resources from HALL OF GREATNESS. Explore the collection and find something worth keeping."

Create public boards:
1. Printable Wall Art & Home Decor
2. Inspirational Art & Meaningful Quotes
3. Elegant Gallery Wall Ideas
4. Fine Art for Modern Interiors
5. Digital Books & Learning Resources
6. AI Learning & Practical Skills

Use descriptive board descriptions, natural English keywords, and original cover images. Avoid keyword stuffing.

## Pin publishing standard
- Create original vertical creative assets, preferably 2:3 (e.g. 1000 × 1500 px).
- Use one clear product/story per Pin, strong visual hierarchy, legible mobile-first text, and honest product mockups.
- Each Pin needs a unique, accurate title, useful description, relevant board, and direct destination URL to the exact product page or Gumroad checkout.
- Add clear disclosure that the item is a digital download where relevant; do not imply a physical print will be shipped.
- Use descriptive image alt text.
- Do not use copyrighted artwork, third-party logos, misleading mockups, or unlicensed fonts/assets.

## Initial 30-day pilot
- Start with 12 proven products selected from the existing catalog.
- Prepare 2–3 distinct, non-duplicative creative concepts per product.
- Publish consistently: begin with 1–2 high-quality Pins per day, then adjust using analytics.
- Test product-focused, room-context, and detail/crop creative angles.
- Keep a campaign log: publish date, product ID, Pin URL, destination URL, creative concept, board, impressions, saves, outbound clicks, and attributable sales.

## Measurement
Track:
- Impressions and reach
- Saves
- Outbound clicks and outbound click-through rate
- Landing-page sessions
- Add-to-cart / checkout starts where measurable
- Gumroad sales and revenue attributable to Pinterest

Use consistent UTM parameters on destination links, for example:
utm_source=pinterest&utm_medium=organic&utm_campaign=evergreen_art&utm_content=<product-slug>-<creative-angle>

Never overwrite or remove existing campaign parameters without checking the destination URL first.

## Website ownership and tracking
After the business account is created:
1. Claim the storefront domain in Pinterest Business settings using the HTML tag or HTML file method supported by Pinterest Pages.
2. Add only the account-specific verification tag/file after the owner provides it; keep verification tokens out of public source history where possible.
3. Confirm successful verification inside Pinterest.
4. Install Pinterest Tag only after confirming the supported integration and reviewing the storefront's privacy/cookie disclosures.
5. Test page visits and conversion events before relying on attribution.

## API and automation roadmap
Pinterest API supports authenticated management of Pins and boards, and analytics. An app must be registered and authorized through Pinterest OAuth. Start with the minimum required scopes:
- boards:read
- boards:write
- pins:read
- pins:write

Do not request advertising or catalog scopes until a specific, approved use case exists. Store OAuth secrets and tokens only in an approved secret manager / GitHub Actions secrets, never in committed files. API access and app approval are not guaranteed.

Potential automation after account authorization:
- Generate a reviewable Pin content queue from approved catalog metadata.
- Validate that every destination URL resolves to the correct product.
- Produce UTM-tagged links without changing canonical product URLs.
- Publish only after human approval.
- Retrieve Pin analytics and create a weekly performance summary.

## Account connection with ChatGPT
A social management connector may be used if it explicitly supports Pinterest publishing and analytics for the connected plan/account. Verify Pinterest channel support before relying on it. Do not share account passwords in chat. Use the provider's official OAuth connection flow.

## Launch checklist
- [ ] Owner confirms access to the existing Pinterest Business account
- [ ] Profile name, username, bio, and website reviewed
- [ ] Storefront website claimed successfully
- [ ] Six public boards created and descriptions checked
- [ ] First 12 products selected without changing catalog data
- [ ] 24–36 original Pins prepared and reviewed
- [ ] Destination links and UTM parameters tested
- [ ] Privacy and tracking disclosures reviewed before tag installation
- [ ] Organic pilot launched
- [ ] First 7-day analytics review completed
- [ ] API integration feasibility and app approval checked before automation

## Official references
- Business account: https://help.pinterest.com/en/business/article/get-a-business-account
- Claim website: https://help.pinterest.com/en/business/article/claim-your-website
- Create boards and Pins: https://developers.pinterest.com/docs/work-with-organic-content-and-users/create-boards-and-pins/
- API authentication: https://developers.pinterest.com/docs/getting-started/set-up-authentication-and-authorization/
- API overview: https://developers.pinterest.com/docs/api/v5/introduction/
- Catalog requirements: https://help.pinterest.com/en/business/article/before-you-get-started-with-catalogs
