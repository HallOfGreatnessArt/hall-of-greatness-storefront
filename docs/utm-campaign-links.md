# HALL OF GREATNESS — Campaign link register

Canonical public gallery (use this when no campaign measurement is needed):

https://hallofgreatnessart.github.io/hall-of-greatness-storefront/

## Standard campaign naming

- Campaign: `hog_gallery_evergreen_2026`
- Organic social medium: `social`
- Paid social medium: `paid_social`
- Messaging medium: `messaging`
- Referral medium: `referral`
- Keep all values lowercase and use the same spelling every time.

## Ready-to-publish gallery links

| Channel | Campaign URL |
|---|---|
| Facebook organic | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=facebook&utm_medium=social&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_link |
| Facebook paid ads | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=facebook&utm_medium=paid_social&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_ad |
| Instagram | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=instagram&utm_medium=social&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_link |
| Pinterest | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=pinterest&utm_medium=social&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_pin |
| TikTok | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=tiktok&utm_medium=social&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_bio |
| YouTube | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=youtube&utm_medium=video&utm_campaign=hog_gallery_evergreen_2026&utm_content=video_description |
| WhatsApp | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=whatsapp&utm_medium=messaging&utm_campaign=hog_gallery_evergreen_2026&utm_content=direct_share |
| Telegram | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=telegram&utm_medium=messaging&utm_campaign=hog_gallery_evergreen_2026&utm_content=direct_share |
| ChatGPT | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=chatgpt&utm_medium=referral&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_reference |
| Email | https://hallofgreatnessart.github.io/hall-of-greatness-storefront/?utm_source=email&utm_medium=email&utm_campaign=hog_gallery_evergreen_2026&utm_content=gallery_link |

## What the storefront tracking helper does

The shared `assets/utm-attribution.js` script:

1. Reads campaign tags on the first gallery or product-page visit.
2. Remembers them for the current browser tab/session.
3. Carries them through internal product and collection landing-page links.
4. Adds the same campaign tags to links leading to `alshayebemad.gumroad.com`, without removing existing checkout parameters such as `wanted=true`.
5. If a Facebook URL arrives with only `fbclid`, labels it as `facebook / social`; it does not guess whether that click was paid or organic.
6. If no UTM tags exist, it can use the referring domain as a fallback source.

The helper does not install cookies, send data to a third-party analytics service, or collect personal information. Gumroad receives the UTM tags on the product URL and can attribute clicks and qualifying purchases in its UTM Links analytics.

## Reporting

In Gumroad, open **Analytics → Links** to review UTM link clicks, sales, revenue, and conversion rate. Gumroad documents a 7-day attribution window for purchases following a UTM-link click. Its standard Sales Analytics also shows product views, purchases, revenue, and referrers.

Use Gumroad's recorded sales as the source of truth for purchases. Gallery link clicks and Gumroad product views are not completed purchases.

## Important

- The clean canonical gallery URL remains unchanged and should be used in the website's canonical and social metadata.
- Use the channel-specific links above when publishing promotional posts.
- Use a different `utm_content` value for each creative/placement you want to compare.
- A Facebook `fbclid` alone does not reveal whether a click was organic or paid. Use the separate Facebook links above to distinguish those campaigns.
- This implementation forwards UTM values to Gumroad. It does not add a Google Analytics property or Meta/TikTok pixel. Those require their own account IDs and separate consent/privacy decisions.
