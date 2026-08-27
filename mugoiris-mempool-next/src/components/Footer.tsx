import { siteConfig } from "@/lib/site-config";
import styles from "./Footer.module.css";

export default function Footer() {
  const year = new Date().getFullYear();

  return (
    <footer className={styles.footer}>
      <div className={`container-wide ${styles.footerInner}`}>
        <p className="eyebrow">
          © {year} {siteConfig.author} · built with Next.js + TypeScript
        </p>
        <ul className={styles.links}>
          {siteConfig.social.github && (
            <li>
              <a href={siteConfig.social.github}>GitHub</a>
            </li>
          )}
          {siteConfig.social.twitter && (
            <li>
              <a href={siteConfig.social.twitter}>X</a>
            </li>
          )}
          {siteConfig.social.medium && (
            <li>
              <a href={siteConfig.social.medium}>Medium archive</a>
            </li>
          )}
          <li>
            <a href="/rss.xml">RSS</a>
          </li>
          <li>
            <a href="/gallery">Gallery</a>
          </li>
        </ul>
      </div>
    </footer>
  );
}
