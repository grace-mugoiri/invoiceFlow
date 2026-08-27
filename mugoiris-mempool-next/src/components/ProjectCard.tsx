import Link from "next/link";
import type { Project, ProjectStatus } from "@/types/content";
import styles from "./ProjectCard.module.css";

interface ProjectCardProps {
  project: Project;
}

const statusLabel: Record<ProjectStatus, string> = {
  shipped: "Shipped",
  "in-progress": "In progress",
  archived: "Archived",
};

const statusDotClass: Record<ProjectStatus, string> = {
  shipped: styles.dotShipped,
  "in-progress": styles.dotInProgress,
  archived: "",
};

export default function ProjectCard({ project }: ProjectCardProps) {
  return (
    <article className={styles.projectCard}>
      <Link href={`/portfolio/${project.slug}`} className={styles.projectLink}>
        <p className={styles.status}>
          <span className={`${styles.dot} ${statusDotClass[project.status]}`} />
          {statusLabel[project.status]}
        </p>
        <h3 className={styles.title}>{project.name}</h3>
        <p className={styles.summary}>{project.summary}</p>
        {project.stack.length > 0 && (
          <p className={styles.stack}>{project.stack.join(" · ")}</p>
        )}
      </Link>
      <div className={styles.externalLinks}>
        {project.repoUrl && <a href={project.repoUrl}>View source →</a>}
        {project.liveUrl && <a href={project.liveUrl}>Live →</a>}
      </div>
    </article>
  );
}
