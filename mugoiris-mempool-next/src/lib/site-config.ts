export const siteConfig = {
  name: "Grace Mugoiri",
  title: "Mugoiri's Mempool",
  tagline: "Where transactions — and ideas — wait to confirm.",
  description:
    "Bitcoin & Lightning developer. Writing about protocol internals, dev notes, and building in the African Bitcoin ecosystem.",
  url: "https://mugoirismempool.dev", // TODO: replace once you have a domain
  author: "Grace Mugoiri",
  email: "hello@example.com", // TODO: replace
  social: {
    github: "https://github.com/your-handle", // TODO: replace
    twitter: "https://x.com/GraciaMugoiri",
    nostr: "", // TODO: add your npub / njump link
    medium: "https://gracemugoiri.medium.com",
  },
  nav: [
    { label: "Blog", href: "/blog" },
    { label: "Portfolio", href: "/portfolio" },
    { label: "About", href: "/about" },
    { label: "Gallery", href: "/gallery" },
  ],
  // Short "currently" line shown on the homepage — update often, it signals momentum.
  currentlyBuilding: "Now digging into Lightning channel internals.",

  // Structured credential shown as a badge in the hero. Set to null to hide it.
  credential: {
    label: "Btrust Builders",
    detail: "Ranked #4 of the top 6 developers in cohort",
    rank: 4,
    outOf: 6,
  } as { label: string; detail: string; rank: number; outOf: number } | null,
} as const;
