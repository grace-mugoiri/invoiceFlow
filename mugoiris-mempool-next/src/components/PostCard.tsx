import Link from "next/link";
import TagBadge from "./TagBadge";
import type { BlogPost } from "@/types/content";
import styles from "./PostCard.module.css";

interface PostCardProps {
  post: BlogPost;
}

export default function PostCard({ post }: PostCardProps) {
  const formattedDate = new Date(post.pubDate).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });

  return (
    <article className={styles.postCard}>
      <Link href={`/blog/${post.slug}`} className={styles.postLink}>
        <p className={styles.meta}>
          <span>{formattedDate}</span>
          <span className={styles.dot}>·</span>
          <span>{post.readingTime} min read</span>
        </p>
        <h3 className={styles.title}>{post.title}</h3>
        <p className={styles.description}>{post.description}</p>
        {post.tags.length > 0 && (
          <div className={styles.tags}>
            {post.tags.map((tag) => (
              <TagBadge key={tag} label={tag} />
            ))}
          </div>
        )}
      </Link>
    </article>
  );
}
