import fs from "node:fs";
import path from "node:path";
import matter from "gray-matter";
import { remark } from "remark";
import remarkHtml from "remark-html";
import type {
  BlogPost,
  BlogPostFrontmatter,
  Project,
  ProjectFrontmatter,
} from "@/types/content";

const BLOG_DIR = path.join(process.cwd(), "content", "blog");
const PROJECTS_DIR = path.join(process.cwd(), "content", "projects");

async function markdownToHtml(markdown: string): Promise<string> {
  const result = await remark().use(remarkHtml).process(markdown);
  return result.toString();
}

function readSlugs(dir: string): string[] {
  if (!fs.existsSync(dir)) return [];
  return fs
    .readdirSync(dir)
    .filter((file) => file.endsWith(".md"))
    .map((file) => file.replace(/\.md$/, ""));
}

// ---------- Blog ----------

export async function getBlogPost(slug: string): Promise<BlogPost> {
  const filePath = path.join(BLOG_DIR, `${slug}.md`);
  const raw = fs.readFileSync(filePath, "utf-8");
  const { data, content } = matter(raw);
  const frontmatter = data as BlogPostFrontmatter;
  const contentHtml = await markdownToHtml(content);
  return { ...frontmatter, slug, contentHtml };
}

export function getBlogSlugs(): string[] {
  return readSlugs(BLOG_DIR);
}

export async function getAllBlogPosts(): Promise<BlogPost[]> {
  const slugs = getBlogSlugs();
  const posts = await Promise.all(slugs.map((slug) => getBlogPost(slug)));
  return posts
    .filter((post) => !post.draft)
    .sort((a, b) => (a.pubDate < b.pubDate ? 1 : -1));
}

// ---------- Projects ----------

export async function getProject(slug: string): Promise<Project> {
  const filePath = path.join(PROJECTS_DIR, `${slug}.md`);
  const raw = fs.readFileSync(filePath, "utf-8");
  const { data, content } = matter(raw);
  const frontmatter = data as ProjectFrontmatter;
  const contentHtml = await markdownToHtml(content);
  return { ...frontmatter, slug, contentHtml };
}

export function getProjectSlugs(): string[] {
  return readSlugs(PROJECTS_DIR);
}

export async function getAllProjects(): Promise<Project[]> {
  const slugs = getProjectSlugs();
  return Promise.all(slugs.map((slug) => getProject(slug)));
}
