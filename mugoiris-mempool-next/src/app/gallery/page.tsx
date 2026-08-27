import type { Metadata } from "next";
import styles from "./page.module.css";

export const metadata: Metadata = {
  title: "Gallery",
  description: "A photo collection.",
};

// Simple array for now. Move to content/gallery + a loader if this grows large.
const photos: { src: string; alt: string }[] = [
  // { src: "/images/gallery/example.jpg", alt: "Describe the photo" },
];

export default function GalleryPage() {
  return (
    <section className={`container-wide ${styles.page}`}>
      <p className="eyebrow">Gallery</p>
      <h1>A few photos</h1>
      <p className={styles.intro}>Not the main event here — just a personal collection.</p>

      <div className={styles.grid}>
        {photos.map((photo) => (
          // eslint-disable-next-line @next/next/no-img-element
          <img key={photo.src} src={photo.src} alt={photo.alt} loading="lazy" />
        ))}
        {photos.length === 0 && (
          <p className={styles.empty}>
            Drop images into public/images/gallery and list them above.
          </p>
        )}
      </div>
    </section>
  );
}
