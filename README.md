# Minimal Systems Engineering Portfolio

A fast, calm, engineering-focused personal portfolio scaffold.

**Implemented now (by design):**
- Homepage (`index.html`)
- Contact page (`contact.html`)
- Shared components (`/components`)
- Section partials (`/sections`)
- Lightweight styling system (`assets/css/styles.css`)
- Featured projects data + render (`data/featured-projects.json`)

**Not implemented yet (placeholders only):**
- Blog system
- Projects archive
- Experience page/timeline

---

## Quick Start

Because this site uses HTML partial includes via `fetch()`, you should run it over HTTP (not `file://`).

### Option A: Python

```bash
cd portfolio
python3 -m http.server 5173 --directory .
# open: http://localhost:5173/
```

### Option B: Node scripts (also works)

```bash
cd portfolio
npm install
npm run serve
```

---

## TailwindCSS (Current State)

This scaffold uses the **Tailwind CDN** for speed of setup.

### Future upgrade (recommended)

For best performance, switch to compiled Tailwind output:

1. Update HTML to load `assets/css/tailwind.output.css` instead of the CDN script.
2. Run:

```bash
npm install
npm run build:css
```

---

## Deployment

This is static HTML — deploy anywhere:
- GitHub Pages
- Netlify
- Cloudflare Pages
- Vercel (static)

Ensure your platform serves `index.html` at `/`.

---

## Folder Structure

- `index.html` / `contact.html`: top-level pages
- `components/`: shared pieces (navbar, footer, templates)
- `sections/`: homepage sections (hero, about, skills, featured projects, CTAs)
- `assets/css/`: styling (custom CSS + future Tailwind input)
- `assets/js/`: minimal JS (HTML includes + featured projects rendering)
- `assets/images/`: images (headshot placeholder today)
- `data/`: JSON data (featured projects)
- `future/`: reserved for later expansions

---

## Roadmap (TODO)

- TODO(blog): Add writing system (/blog or /writing)
- TODO(projects): Add projects archive (/projects)
- TODO(experience): Add experience timeline (/experience)
- Replace Tailwind CDN with compiled CSS output for faster loads
- Replace placeholders (name, links, headshot) with real content
- Add basic analytics only if desired (privacy-friendly)

---

## Stitch Assets

You referenced a Stitch project with IDs for screens and assets.
To integrate them, we need a working **Stitch MCP server** configured in `~/.hermes/profiles/website/config.yaml` under `mcp_servers`.

If you paste the Stitch MCP server config (command+args or URL), I’ll wire it up and pull:
- Design system tokens
- Screens
- Headshot image

Then we’ll apply them to this scaffold.
