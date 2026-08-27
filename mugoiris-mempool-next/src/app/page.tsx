import Link from "next/link";
import PostCard from "@/components/PostCard";
import ConfirmStrip from "@/components/ConfirmStrip";
import CredentialBadge from "@/components/CredentialBadge";
import { siteConfig } from "@/lib/site-config";
import { getAllBlogPosts, getAllProjects } from "@/lib/content";
import styles from "./page.module.css";

export default async function HomePage() {
  const posts = await getAllBlogPosts();
  const latestPosts = posts.slice(0, 3);

  const projects = await getAllProjects();
  const featuredProject = projects.find((p) => p.featured) ?? projects[0];

  return (
    <>
      <section className={`container ${styles.hero}`}>
        <ConfirmStrip label="Status" total={6} confirmed={6} />
        <h1>{siteConfig.name}</h1>
        <p className={styles.tagline}>{siteConfig.tagline}</p>
        <p className={styles.description}>{siteConfig.description}</p>

        {siteConfig.credential && (
          <CredentialBadge
            label={siteConfig.credential.label}
            detail={siteConfig.credential.detail}
            rank={siteConfig.credential.rank}
            outOf={siteConfig.credential.outOf}
          />
        )}

        <div className={styles.currently}>
          <span className="eyebrow">Currently</span>
          <p>{siteConfig.currentlyBuilding}</p>
        </div>
      </section>

      {latestPosts.length > 0 && (
        <section className={`container ${styles.section}`}>
          <div className={styles.sectionHead}>
            <h2>Latest writing</h2>
            <Link href="/blog" className={styles.seeAll}>
              All posts →
            </Link>
          </div>
          {latestPosts.map((post) => (
            <PostCard key={post.slug} post={post} />
          ))}
        </section>
      )}

      {featuredProject && (
        <section className={`container ${styles.section}`}>
          <div className={styles.sectionHead}>
            <h2>Featured project</h2>
            <Link href="/portfolio" className={styles.seeAll}>
              All projects →
            </Link>
          </div>
          <Link
            href={`/portfolio/${featuredProject.slug}`}
            className={styles.featuredLink}
          >
            <h3>{featuredProject.name}</h3>
            <p>{featuredProject.summary}</p>
          </Link>
        </section>
      )}
    </>
  );
}
