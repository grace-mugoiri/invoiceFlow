import styles from "./ConfirmStrip.module.css";

interface ConfirmStripProps {
  total?: number;
  confirmed?: number;
  label?: string;
}

export default function ConfirmStrip({
  total = 6,
  confirmed = 6,
  label,
}: ConfirmStripProps) {
  return (
    <div className={styles.confirmStrip} role="presentation">
      {label && <span className={styles.confirmLabel}>{label}</span>}
      <span className={styles.blocks}>
        {Array.from({ length: total }).map((_, i) => (
          <span
            key={i}
            className={`${styles.block} ${i < confirmed ? styles.blockConfirmed : ""}`}
          />
        ))}
      </span>
    </div>
  );
}
