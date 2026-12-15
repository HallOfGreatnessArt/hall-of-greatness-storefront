/* HALL OF GREATNESS — Art & Decor checkout routing.
 * Gumroad remains the primary checkout.
 * Later, define window.HOG_ART_DIRECT_CHECKOUTS before this file:
 * { "product-permalink": { url: "https://provider.example/checkout", label: "Independent checkout" } }
 */
(function (root) {
  "use strict";
  const directLinks = root.HOG_ART_DIRECT_CHECKOUTS &&
    typeof root.HOG_ART_DIRECT_CHECKOUTS === "object"
    ? root.HOG_ART_DIRECT_CHECKOUTS : Object.create(null);

  function safeHttpsUrl(value) {
    if (typeof value !== "string" || !value.trim()) return "";
    try {
      const url = new URL(value.trim());
      if (url.protocol !== "https:" || url.username || url.password) return "";
      return url.href;
    } catch (_error) {
      return "";
    }
  }

  function gumroadUrl(product) {
    const value = safeHttpsUrl(product && product.url);
    if (!value) return "";
    const url = new URL(value);
    const hosts = ["alshayebemad.gumroad.com", "gumroad.com", "www.gumroad.com"];
    if (!hosts.includes(url.hostname.toLowerCase())) return "";
    if (!/^\/l\/[^/]+\/?$/i.test(url.pathname)) return "";
    return url.href;
  }

  function independentCheckout(product) {
    const permalink = String(product && product.permalink || "");
    if (!permalink || !Object.prototype.hasOwnProperty.call(directLinks, permalink)) return null;
    const configured = directLinks[permalink];
    const record = typeof configured === "string" ? {url: configured} : configured;
    if (!record || typeof record !== "object") return null;
    const url = safeHttpsUrl(record.url);
    if (!url) return null;
    const label = typeof record.label === "string" && record.label.trim()
      ? record.label.trim() : "Independent checkout";
    return Object.freeze({url, label});
  }

  root.HOG_ART_COMMERCE = Object.freeze({gumroadUrl, independentCheckout});
})(window);
