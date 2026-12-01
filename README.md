# Reliance Tax BD

Static website for a tax and VAT consultancy (individual and company tax, VAT, withholding) with a blog. Plain HTML/CSS/JS, no framework, free to host.

## Structure

```
src/config.json      phone, email, WhatsApp, site URL (edit this first)
src/pages/           home, services, about, contact, blog index, 404
src/posts/           one file per blog post
src/templates/       shared header/footer and blog post layout
src/static/          css, js, favicon (copied as-is)
build.py             builds everything into public/
public/              generated site (this is what gets deployed)
render.yaml          Render static site settings
```

## First-time setup (5 minutes)

1. Open `src/config.json` and replace the placeholder phone, WhatsApp number, email, address and site URL.
2. Open `src/static/js/main.js` and set `WHATSAPP_NUMBER` and `EMAIL_ADDRESS` (used by the contact form).
3. Open `src/pages/about.html` and replace the three team placeholders with your names and short bios.
4. Run `python3 build.py`.
5. Commit and push, including the `public/` folder.

## Add a blog post

1. Copy any file in `src/posts/` and rename it. The filename becomes the URL: `my-post.html` becomes `/blog/my-post/`.
2. Edit the header lines at the top (`title`, `date` as YYYY-MM-DD, `category`, `read` minutes, `excerpt`), then write the body in HTML below the `---` line.
3. Run `python3 build.py`, commit, push. Render redeploys automatically.

## Deploy on Render (free static site)

1. Push this repo to GitHub.
2. In Render: New + > Static Site > connect the repo.
3. Build command: leave empty. Publish directory: `public`.
4. After the first deploy, put the live URL in `site_url` in `src/config.json`, rebuild and push so the sitemap and canonical links are correct.

## Before going live

- Replace every placeholder (phone, email, names).
- Have an experienced adviser read the blog posts and confirm current-year rates, thresholds and deadlines. Tax rules change with each Finance Act.
- Check ICAB rules and any licensing needed for offering tax services under your names.
- Add a Google Search Console property and submit `/sitemap.xml`.
