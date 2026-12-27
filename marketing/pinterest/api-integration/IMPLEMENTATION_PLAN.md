# Pinterest API integration — implementation plan

## Decision
Build a first-party integration for the existing HALL OF GREATNESS Pinterest Business account. Pinterest API v5 is the publishing and analytics interface; Gumroad remains the product/checkout system; GitHub is the source of approved product metadata, creative assets, campaign records, tests, and scheduled orchestration.

This document is a design and readiness plan only. It does not create a Pinterest app, authorize an account, publish Pins, change Gumroad products, add secrets, or deploy production code.

## Verified starting point (2026-12-08)
- The existing Pinterest Business profile is `https://www.pinterest.com/Bestchoice2025/` as confirmed by the owner. Keep this account; do not create another.
- Gumroad creator connection is available. Account: `alshayebemad`; store URL: `https://alshayebemad.gumroad.com/`. The account is email-confirmed and can publish. Discover eligibility is currently reported as false, which is separate from API connectivity.
- The Gumroad product-list endpoint is readable; the first page returned published products. Product details/prices/files must remain unchanged unless the owner separately approves a specific edit.
- GitHub repository access is available for `HallOfGreatnessArt/hall-of-greatness-storefront`; default branch is `main`.
- No Pinterest connector/API credential or authorized Pinterest account is currently available to the assistant. The owner must register the app and complete Pinterest OAuth.

## Target architecture
1. **Catalog reader:** read published Gumroad product metadata (name, summary/description, cover, canonical product URL, product ID). Never change product fields.
2. **Campaign manifest:** maintain a version-controlled, reviewable manifest in GitHub. Each proposed Pin includes product ID, destination URL, board ID, title, description, alt text, UTM campaign/content values, creative asset path, language, and approval state.
3. **Creative preparation:** generate or select original vertical 2:3 Pin artwork. Keep source assets in a dedicated marketing directory; validate dimensions, file type, destination URL, required disclosure, and no missing product asset.
4. **Human approval gate:** no publishing unless the manifest entry is explicitly approved in a reviewed commit/PR or equivalent manual approval event.
5. **Pinterest publisher:** use Pinterest API v5 with OAuth 2.0 and least-privilege scopes. Publish only the approved manifest entry to the specified existing board.
6. **Analytics collector:** read Pin/account analytics where the approved app access tier and scopes permit; store dated aggregate metrics in GitHub artifacts or a report file. Do not store buyer personal data.
7. **Gumroad attribution:** compare Gumroad referrer/UTM sales and analytics with Pinterest outbound-click metrics. Attribution may be incomplete; do not claim deterministic user-level attribution.

## Pinterest prerequisites and constraints
- The owner must use the existing Pinterest Business account to register an app under Pinterest Developers and accept Developer Terms.
- Pinterest reviews app registration for Trial access. App ID and client secret are provided only after approval.
- Register an exact OAuth redirect URI. The redirect handler must be a secure server-side endpoint; GitHub Pages is static and must not be treated as a secure OAuth token-exchange backend.
- Use OAuth 2.0 Authorization Code flow, validate a cryptographically random `state`, exchange the code server-side, and securely persist/refresh tokens.
- Initial minimum scopes for board and Pin management: `boards:read`, `boards:write`, `pins:read`, `pins:write`. Request analytics scopes only after confirming the exact endpoint requirements. Do not request ads, audience, or catalog scopes in this phase.
- Trial access is sandboxed: Pins and boards created under Trial access are visible only to the creator and are not public. Standard access is required for public production publishing; Pinterest reviews an upgrade request and may require a live OAuth demo video and privacy-policy URL.
- Do not attempt public publishing until Standard access and the account's OAuth authorization are confirmed.

## Secret and token handling
- Never put app secrets, access tokens, refresh tokens, OAuth codes, or customer data in source files, issues, PRs, logs, artifacts, or chat.
- Use GitHub Actions secrets only for non-interactive scheduled jobs after a secure OAuth callback/token vault is in place. Prefer an external secret store for refreshable long-lived tokens if available.
- The GitHub connection available in this workspace does not expose repository Actions-secret administration. Secrets will need to be added by the owner in GitHub Settings or through an approved secure secret-management integration.
- Mask sensitive values in logs; never print environment variables; rotate/revoke credentials immediately if exposed.

## Gumroad integration
- Use the connected Gumroad read operations for product listing and approved product metadata only.
- Do not assume Gumroad webhooks are configured. For an initial low-risk version, scheduled read-only catalog sync is sufficient; later evaluate official Gumroad ping/webhook verification before event-driven automation.
- Do not change product prices, titles, descriptions, files, covers, published state, or checkout URLs.
- Keep Pinterest destination links pointed at the exact canonical Gumroad product URL or approved storefront product URL. Add UTM parameters without changing the underlying product slug or existing query parameters.

## GitHub implementation stages
### Stage 0 — prerequisites and account registration
- Owner signs in to the existing Pinterest Business account.
- Owner registers the app and submits the Trial access request.
- Owner supplies only non-secret configuration values when requested (App ID, approved redirect URI, app access tier); never send the client secret or tokens in chat.
- Agree on a secure OAuth callback host and privacy-policy URL before implementation.

### Stage 1 — read-only validation
- Implement configuration validation and API client health checks.
- Authorize read-only access first where practical; list the owner's boards and Pins.
- Save a private, minimal board inventory without publishing or editing anything.
- Test pagination, rate-limit handling, 401/403 behavior, and token refresh.

### Stage 2 — sandbox publishing
- Use Trial access to create a private test board and one clearly labeled test Pin.
- Verify image upload/source URL, title, description, link, alt text, board assignment, and returned Pin ID.
- Confirm the test Pin is visible only to the creator; delete the test entity after owner review if requested.
- No production Pins are published in this stage.

### Stage 3 — production-readiness review
- Request Standard access from Pinterest when the app meets requirements.
- Prepare a short demo showing the OAuth authorization flow and live Pinterest API integration.
- Review privacy policy, data retention, scopes, and Pinterest Developer Guidelines.
- Require owner approval before requesting Standard access or enabling production publishing.

### Stage 4 — controlled production pilot
- Select a small set of owner-approved products and existing boards.
- Prepare 2 distinct creative concepts per selected product.
- Run URL and creative QA; create a preview/manifest report.
- Publish only after explicit approval, initially at a low cadence.
- Record Pin IDs, URLs, board, timestamps, and aggregate analytics.

### Stage 5 — scheduled operations
- Add GitHub Actions for catalog refresh, queue validation, approved publishing, and weekly analytics.
- Use concurrency controls, idempotency keys/manifest status, retry with backoff for 429/5xx, and fail closed on missing approval or invalid credentials.
- Keep production workflow disabled until Standard access and the first manually approved pilot succeed.

## Acceptance criteria
- Existing Pinterest account is authorized through official OAuth; no password sharing.
- App access tier and scopes are documented.
- Read-only board/Pin inventory succeeds.
- Trial sandbox test succeeds without public visibility.
- No secrets appear in Git history, logs, artifacts, or chat.
- Every proposed Pin resolves to the correct product and contains a digital-download disclosure where applicable.
- A human approval gate blocks all unapproved publication.
- No Gumroad product data or storefront production files are changed by the integration.
- Production publishing remains disabled until Standard access is granted and the owner approves the pilot.

## Official Pinterest references
- Connect/register an app: https://developers.pinterest.com/docs/getting-started/connect-app/
- OAuth authentication and authorization: https://developers.pinterest.com/docs/getting-started/set-up-authentication-and-authorization/
- Create boards and Pins: https://developers.pinterest.com/docs/work-with-organic-content-and-users/create-boards-and-pins/
- Access tiers and Trial sandbox restrictions: https://developers.pinterest.com/docs/key-concepts/access-tiers/
- API overview and analytics: https://developers.pinterest.com/docs/api/v5/introduction/
