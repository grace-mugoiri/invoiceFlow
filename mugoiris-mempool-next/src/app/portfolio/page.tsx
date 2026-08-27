import type { Metadata } from "next";
import ProjectCard from "@/components/ProjectCard";
import { getAllProjects } from "@/lib/content";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "Portfolio",
  description: "Projects — Bitcoin, Lightning, and general dev work.",
};

export default async function PortfolioIndexPage() {
  const projects = await getAllProjects();

  return (
    <section className={`container-wide ${styles.page}`}>
      <p className="eyebrow">Portfolio</p>
      <h1>Projects</h1>
      <p className={styles.intro}>
        Things I&apos;ve built. Open source contributions and side projects
        included.
      </p>

      <div className={styles.grid}>
        {projects.map((project) => (
          <ProjectCard key={project.slug} project={project} />
        ))}
        {projects.length === 0 && (
          <p className={styles.empty}>
            No projects yet — add one to content/projects.
          </p>
        )}
      </div>
    </section>
  );
}
