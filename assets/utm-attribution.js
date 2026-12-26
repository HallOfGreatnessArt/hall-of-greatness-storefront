/* HALL OF GREATNESS — campaign attribution hand-off
   Carries UTM campaign labels from the gallery to product pages and Gumroad.
   No analytics cookies, third-party pixels, or personal data are collected here.
*/
(function () {
  "use strict";

  var STORAGE_KEY = "hog_campaign_attribution_v1";
  var KEYS = [
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_content",
    "utm_term",
    "utm_id",
    "utm_source_platform"
  ];
  var SOCIAL_HOSTS = {
    "facebook.com": "facebook",
    "l.facebook.com": "facebook",
    "m.facebook.com": "facebook",
    "instagram.com": "instagram",
    "l.instagram.com": "instagram",
    "pinterest.com": "pinterest",
    "www.pinterest.com": "pinterest",
    "tiktok.com": "tiktok",
    "www.tiktok.com": "tiktok",
    "youtube.com": "youtube",
    "www.youtube.com": "youtube",
    "youtu.be": "youtube",
    "wa.me": "whatsapp",
    "whatsapp.com": "whatsapp",
    "t.me": "telegram",
    "chatgpt.com": "chatgpt",
    "www.google.com": "google",
    "google.com": "google"
  };

  function safeRead() {
    try {
      var value = sessionStorage.getItem(STORAGE_KEY);
      return value ? JSON.parse(value) : {};
    } catch (_) {
      return {};
    }
  }

  function safeWrite(value) {
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(value));
    } catch (_) {}
  }

  function discoverAttribution() {
    var current = new URL(window.location.href);
    var values = {};
    KEYS.forEach(function (key) {
      var value = current.searchParams.get(key);
      if (value) values[key] = value;
    });

    /* Facebook's click ID is not a campaign label. Map it to a neutral
       Facebook/social source when the shared URL has no explicit UTM tags. */
    if (!values.utm_source && current.searchParams.has("fbclid")) {
      values.utm_source = "facebook";
      values.utm_medium = "social";
      values.utm_content = "fbclid_referral";
    }

    if (!values.utm_source && document.referrer) {
      try {
        var host = new URL(document.referrer).hostname.toLowerCase().replace(/^www\./, "");
        var source = SOCIAL_HOSTS[host] || host;
        if (source && source !== window.location.hostname) {
          values.utm_source = source;
          values.utm_medium = (
            source === "facebook" || source === "instagram" ||
            source === "pinterest" || source === "tiktok" ||
            source === "youtube"
          ) ? "social" : (
            source === "whatsapp" || source === "telegram" ? "messaging" : "referral"
          );
          values.utm_content = "referral_detected";
        }
      } catch (_) {}
    }

    if (values.utm_source) {
      if (!values.utm_medium) values.utm_medium = "referral";
      if (!values.utm_campaign) values.utm_campaign = "hog_gallery_evergreen_2026";
      safeWrite(values);
      return values;
    }

    return safeRead();
  }

  var attribution = discoverAttribution();
  if (!attribution || !attribution.utm_source) return;

  function enrich(raw) {
    try {
      var url = new URL(raw, window.location.href);
      var isInternal = url.origin === window.location.origin;
      var isGumroad = /(^|\.)gumroad\.com$/i.test(url.hostname);
      if (!isInternal && !isGumroad) return raw;

      KEYS.forEach(function (key) {
        if (attribution[key] && !url.searchParams.has(key)) {
          url.searchParams.set(key, attribution[key]);
        }
      });
      return url.href;
    } catch (_) {
      return raw;
    }
  }

  function updateElement(element) {
    if (!element || element.nodeType !== 1) return;
    if (element.matches && element.matches("a[href]")) {
      var href = element.getAttribute("href");
      if (element.hasAttribute("data-hog-direct-product")) return;
      if (href && href.charAt(0) !== "#" && !/^(mailto:|tel:|javascript:)/i.test(href)) {
        var updated = enrich(href);
        if (updated !== href) element.setAttribute("href", updated);
      }
    }
    if (element.hasAttribute && element.hasAttribute("data-product-url")) {
      var productUrl = element.getAttribute("data-product-url");
      var updatedProductUrl = enrich(productUrl);
      if (updatedProductUrl !== productUrl) {
        element.setAttribute("data-product-url", updatedProductUrl);
      }
    }
  }

  function scan(root) {
    updateElement(root);
    if (root && root.querySelectorAll) {
      root.querySelectorAll("a[href], [data-product-url]").forEach(updateElement);
    }
  }

  scan(document);
  document.addEventListener("click", function (event) {
    var anchor = event.target && event.target.closest ? event.target.closest("a[href]") : null;
    var card = event.target && event.target.closest ? event.target.closest("[data-product-url]") : null;
    if (anchor) updateElement(anchor);
    if (card) updateElement(card);
  }, true);

  if ("MutationObserver" in window && document.documentElement) {
    var observer = new MutationObserver(function (records) {
      records.forEach(function (record) {
        record.addedNodes.forEach(function (node) {
          if (node.nodeType === 1) scan(node);
        });
      });
    });
    observer.observe(document.documentElement, { childList: true, subtree: true });
  }
})();