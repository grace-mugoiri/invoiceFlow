# Mugoiri's Mempool (Next.js)

Personal site — blog, portfolio, and a small photo gallery. Built with
[Next.js](https://nextjs.org) (App Router) + TypeScript end to end — every
file is `.ts`/`.tsx`, no `.astro` or other templating format.

## Getting started

```bash
npm install
npm run dev       # http://localhost:3000
```

```bash
npm run build      # production build
npm run start       # serve the production build locally
npm run typecheck   # tsc --noEmit
```

## Where things live

| What | Where |
|---|---|
| Site name, tagline, socials, nav, credential badge | `src/lib/site-config.ts` |
| Blog posts (Markdown) | `content/blog/*.md` |
| Portfolio projects (Markdown) | `content/projects/*.md` |
| Content loading logic (reads + parses Markdown) | `src/lib/content.ts` |
| Content types | `src/types/content.ts` |
| Design tokens (colors, fonts) | `src/app/globals.css` |
| Reusable components | `src/components/*.tsx` |
| Pages / routes | `src/app/**/page.tsx` |
| RSS feed | `src/app/rss.xml/route.ts` |
| Gallery photos | `public/images/gallery/`, listed in `src/app/gallery/page.tsx` |

## How content works

There's no CMS or database — blog posts and projects are plain Markdown
files with YAML frontmatter, parsed at build time by `gray-matter` and
converted to HTML with `remark`. `src/lib/content.ts` is the only place that
touches the filesystem; every page just imports functions from it.

## Adding a new blog post

Create `content/blog/my-post.md`:

```md
---
title: "Your Title"
description: "One sentence for previews and SEO."
pubDate: "2026-08-01"
tags: ["bitcoin", "lightning"]
readingTime: 6
draft: false
---

Your Markdown content here.
```

The route `/blog/my-post` is generated automatically at build time via
`generateStaticParams`.

## Adding a new project

Same pattern in `content/projects/`. Set `featured: true` on one project to
have it show on the homepage. `repoUrl`/`liveUrl` are optional — just leave
them out of the frontmatter entirely if you don't have one yet.

## Deploying

Push to GitHub, then connect the repo on [Vercel](https://vercel.com)
(Next.js's own platform, zero config) or [Netlify](https://netlify.com).
Update `url` in `src/lib/site-config.ts` to your real domain once you have
one — it's used in metadata and the RSS feed.

## Before you launch

- [ ] Fill in real values in `src/lib/site-config.ts` (email, GitHub, Nostr, domain)
- [ ] Replace the placeholder blog post and project with real content
- [ ] Write your real bio in `src/app/about/page.tsx`
- [ ] Add a few images to `public/images/gallery/` and list them in `src/app/gallery/page.tsx`
- [ ] Add an Open Graph image (`public/og-image.png`) and reference it in `src/app/layout.tsx` metadata
