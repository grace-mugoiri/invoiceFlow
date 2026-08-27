import type { Metadata } from "next";
import { siteConfig } from "@/lib/site-config";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "About",
  description: "About Grace Mugoiri — Bitcoin & Lightning developer.",
};

export default function AboutPage() {
  return (
    <section className={`container ${styles.page}`}>
      <p className="eyebrow">About</p>
      <h1>Hi, I&apos;m {siteConfig.name}.</h1>

      <div className={styles.prose}>
        <p>
          Replace this with your real bio: how you got into Bitcoin
          development, your path through your cohort, and what you&apos;re
          working toward now. Specifics beat generalities here — name the
          program, the language you learned it in, the first time something
          in the protocol actually clicked.
        </p>
        <p>
          I recently finished the Btrust Builders cohort, ranking #4 out of
          the top 6 developers. Replace this with what that program actually
          covered, what you built during it, and what you took away from it —
          reviewers care more about the specifics than the ranking itself.
        </p>
        <p>
          A short personal photo or two can live here — this is the one place
          on the site where a bit of &quot;you&quot; outside of code fits
          naturally.
        </p>
      </div>

      <div className={styles.contact}>
        <span className="eyebrow">Get in touch</span>
        <p>
          <a href={`mailto:${siteConfig.email}`}>{siteConfig.email}</a>
          {" · "}
          <a href={siteConfig.social.github}>GitHub</a>
          {" · "}
          <a href={siteConfig.social.twitter}>X</a>
        </p>
      </div>
    </section>
  );
}
