const ORIGIN = "https://hallofgreatnessart.github.io";
const OWNER = "HallOfGreatnessArt";
const REPO = "hall-of-greatness-storefront";
const BRANCH = "main";
const MAX_BYTES = 15 * 1024 * 1024;

function cors(origin) {
  return {
    "Access-Control-Allow-Origin": ORIGIN,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Authorization, Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}
function json(data, status, origin) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...cors(origin) }
  });
}
function toBase64(bytes) {
  let binary = "";
  const chunk = 0x8000;
  for (let i = 0; i < bytes.length; i += chunk) {
    binary += String.fromCharCode(...bytes.subarray(i, i + chunk));
  }
  return btoa(binary);
}
function safeFilename(name) {
  const cleaned = String(name || "cover.png")
    .normalize("NFKD")
    .replace(/[^a-zA-Z0-9._-]+/g, "-")
    .replace(/-+/g, "-")
    .replace(/^[-.]+|[-.]+$/g, "")
    .slice(0, 100);
  return cleaned || "cover.png";
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") {
      if (origin !== ORIGIN) return new Response(null, { status: 403 });
      return new Response(null, { status: 204, headers: cors(origin) });
    }
    if (origin && origin !== ORIGIN) return json({ error: "Origin not allowed" }, 403, origin);
    const url = new URL(request.url);
    if (url.pathname === "/health" && request.method === "GET") {
      return json({ ok: true, service: "HOG Cover Upload Gateway", mode: "upload-only" }, 200, origin);
    }
    if (url.pathname !== "/upload" || request.method !== "POST") {
      return json({ error: "Not found" }, 404, origin);
    }
    if (!env.ADMIN_TOKEN || !env.GITHUB_TOKEN) {
      return json({ error: "Worker secrets are not configured" }, 503, origin);
    }
    const auth = request.headers.get("Authorization") || "";
    if (auth !== "Bearer " + env.ADMIN_TOKEN) {
      return json({ error: "Unauthorized" }, 401, origin);
    }

    let form;
    try { form = await request.formData(); }
    catch { return json({ error: "Expected multipart form data" }, 400, origin); }

    const file = form.get("file");
    const suppliedName = form.get("filename") || (file && file.name) || "";
    if (!(file instanceof File)) return json({ error: "Missing image file" }, 400, origin);
    const mime = file.type.toLowerCase();
    const ext = safeFilename(suppliedName).toLowerCase().split(".").pop();
    const allowed = {
      "image/png": "png",
      "image/jpeg": "jpg",
      "image/webp": "webp"
    };
    if (!allowed[mime] || allowed[mime] !== ext) {
      return json({ error: "Only matching PNG, JPEG, and WebP images are accepted" }, 415, origin);
    }
    if (file.size < 1 || file.size > MAX_BYTES) {
      return json({ error: "Image must be between 1 byte and 15 MiB" }, 413, origin);
    }

    const filename = safeFilename(suppliedName);
    const path = "protected-covers/" + filename;
    const api = "https://api.github.com/repos/" + OWNER + "/" + REPO + "/contents/" + path;
    const headers = {
      "Authorization": "Bearer " + env.GITHUB_TOKEN,
      "Accept": "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "HOG-Cover-Protection-Worker"
    };

    const existing = await fetch(api + "?ref=" + BRANCH, { headers });
    if (existing.status === 200) {
      return json({ error: "A file with this name already exists; rename it before upload", filename }, 409, origin);
    }
    if (existing.status !== 404) {
      return json({ error: "Could not verify destination on GitHub", status: existing.status }, 502, origin);
    }

    const bytes = new Uint8Array(await file.arrayBuffer());
    const payload = {
      message: "Add protected cover: " + filename,
      content: toBase64(bytes),
      branch: BRANCH
    };
    const uploaded = await fetch(api, {
      method: "PUT",
      headers: { ...headers, "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const result = await uploaded.json().catch(() => ({}));
    if (!uploaded.ok) {
      return json({ error: "GitHub rejected the image upload", status: uploaded.status, details: result.message || null }, 502, origin);
    }
    return json({
      ok: true,
      filename,
      path,
      url: "https://" + OWNER.toLowerCase() + ".github.io/" + REPO + "/" + path,
      commit: result.commit?.sha || null,
      note: "The public Pages URL may take a short time to become available."
    }, 201, origin);
  }
};
