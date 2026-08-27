import type { Metadata } from "next";
import PostCard from "@/components/PostCard";
import { getAllBlogPosts } from "@/lib/content";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "Blog",
  description:
    "Writing on Bitcoin, Lightning, and building in the African Bitcoin ecosystem.",
};

export default async function BlogIndexPage() {
  const posts = await getAllBlogPosts();

  return (
    <section className={`container ${styles.page}`}>
      <p className="eyebrow">Blog</p>
      <h1>Writing</h1>
      <p className={styles.intro}>
        Protocol internals, dev notes, and everything I&apos;m learning in
        public.
      </p>

      <div className={styles.list}>
        {posts.map((post) => (
          <PostCard key={post.slug} post={post} />
        ))}
        {posts.length === 0 && (
          <p className={styles.empty}>No posts yet — add one to content/blog.</p>
        )}
      </div>
    </section>
  );
}
