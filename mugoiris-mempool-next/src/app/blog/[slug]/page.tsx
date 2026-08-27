import type { Metadata } from "next";
import Link from "next/link";
import TagBadge from "@/components/TagBadge";
import { getBlogPost, getBlogSlugs } from "@/lib/content";
import styles from "./page.module.css";

interface PageProps {
  params: { slug: string };
}

export async function generateStaticParams() {
  const slugs = getBlogSlugs();
  return slugs.map((slug) => ({ slug }));
}

export async function generateMetadata({
  params,
}: PageProps): Promise<Metadata> {
  const post = await getBlogPost(params.slug);
  return {
    title: post.title,
    description: post.description,
  };
}

export default async function BlogPostPage({ params }: PageProps) {
  const post = await getBlogPost(params.slug);

  const formattedDate = new Date(post.pubDate).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
  });

  return (
    <article className={`container ${styles.post}`}>
      <Link href="/blog" className={styles.back}>
        ← All posts
      </Link>
      <p className={styles.meta}>
        <span>{formattedDate}</span>
        <span className={styles.dot}>·</span>
        <span>{post.readingTime} min read</span>
      </p>
      <h1>{post.title}</h1>
      {post.tags.length > 0 && (
        <div className={styles.tags}>
          {post.tags.map((tag) => (
            <TagBadge key={tag} label={tag} />
          ))}
        </div>
      )}
      <div
        className="prose"
        dangerouslySetInnerHTML={{ __html: post.contentHtml }}
      />
    </article>
  );
}

// Ensures the build fails loudly on an unknown slug rather than silently
// falling through, since all posts are known at build time.
export const dynamicParams = false;
