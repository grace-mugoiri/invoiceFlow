export interface BlogPostFrontmatter {
  title: string;
  description: string;
  pubDate: string; // ISO date string, e.g. "2026-07-05"
  tags: string[];
  readingTime: number;
  draft: boolean;
}

export interface BlogPost extends BlogPostFrontmatter {
  slug: string;
  contentHtml: string;
}

export type ProjectStatus = "shipped" | "in-progress" | "archived";

export interface ProjectFrontmatter {
  name: string;
  summary: string;
  stack: string[];
  role?: string;
  repoUrl?: string;
  liveUrl?: string;
  featured: boolean;
  status: ProjectStatus;
}

export interface Project extends ProjectFrontmatter {
  slug: string;
  contentHtml: string;
}
