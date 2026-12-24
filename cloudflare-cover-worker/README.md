# HOG Cover Upload Gateway (Cloudflare Worker)

This Worker is an authenticated, upload-only bridge from the Cover Protection Studio to the public GitHub Pages image directory.

## Security model

- The Worker accepts requests only from https://hallofgreatnessart.github.io.
- Uploads require an Authorization: Bearer <ADMIN_TOKEN> header.
- GitHub credentials are stored as encrypted Worker secrets, never in browser code.
- Only PNG, JPEG, and WebP images are accepted; each file is limited to 15 MiB.
- Existing filenames are never overwritten.
- The Worker writes only to protected-covers/ on the main branch.
- This Worker does NOT call Gumroad and does NOT change product covers, prices, files, URLs, descriptions, or publication status.

## Deploy

Create a Worker named hog-cover-upload in the Cloudflare dashboard and paste worker.js into its editor. Then add these encrypted secrets under Settings > Variables and Secrets:

- ADMIN_TOKEN: generate a long random secret; this is the password the browser will send.
- GITHUB_TOKEN: a fine-grained GitHub token restricted to HallOfGreatnessArt/hall-of-greatness-storefront with Contents: Read and write permission only.

Deploy the Worker and test GET /health. Configure the Cover Protection Studio with the resulting https://<worker-subdomain>.workers.dev endpoint and ADMIN_TOKEN locally in the browser session. Never commit either secret to GitHub or put them in index.html.

## Important limitation

Gumroad's connected assistant integration can add a cover from a public URL, but it does not expose cover deletion or reordering. Gumroad's own help documentation says covers can be reordered by dragging them in the product editor and removed there. Therefore this Worker intentionally stops after secure image hosting. A separate approved Gumroad editor step is required to replace the first/main cover; no secondary cover is added automatically.

## Rollback

Delete an uploaded image from the protected-covers/ directory in the GitHub repository after reviewing the exact filename. This does not affect original artwork files or Gumroad products.
