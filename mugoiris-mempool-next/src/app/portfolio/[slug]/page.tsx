import type { Metadata } from "next";
import Link from "next/link";
import { getProject, getProjectSlugs } from "@/lib/content";
import styles from "./page.module.css";

interface PageProps {
  params: { slug: string };
}

export async function generateStaticParams() {
  const slugs = getProjectSlugs();
  return slugs.map((slug) => ({ slug }));
}

export async function generateMetadata({
  params,
}: PageProps): Promise<Metadata> {
  const project = await getProject(params.slug);
  return {
    title: project.name,
    description: project.summary,
  };
}

export default async function ProjectPage({ params }: PageProps) {
  const project = await getProject(params.slug);

  return (
    <article className={`container ${styles.project}`}>
      <Link href="/portfolio" className={styles.back}>
        ← All projects
      </Link>
      <h1>{project.name}</h1>
      <p className={styles.summary}>{project.summary}</p>

      <dl className={styles.facts}>
        {project.role && (
          <>
            <dt>Role</dt>
            <dd>{project.role}</dd>
          </>
        )}
        <dt>Status</dt>
        <dd>{project.status}</dd>
        {project.stack.length > 0 && (
          <>
            <dt>Stack</dt>
            <dd>{project.stack.join(", ")}</dd>
          </>
        )}
      </dl>

      <div className={styles.links}>
        {project.repoUrl && <a href={project.repoUrl}>View source →</a>}
        {project.liveUrl && <a href={project.liveUrl}>Live demo →</a>}
      </div>

      <div
        className="prose"
        dangerouslySetInnerHTML={{ __html: project.contentHtml }}
      />
    </article>
  );
}

export const dynamicParams = false;
