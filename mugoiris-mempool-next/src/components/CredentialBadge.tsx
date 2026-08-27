import ConfirmStrip from "./ConfirmStrip";
import styles from "./CredentialBadge.module.css";

interface CredentialBadgeProps {
  label: string;
  detail: string;
  rank: number;
  outOf: number;
}

export default function CredentialBadge({
  label,
  detail,
  rank,
  outOf,
}: CredentialBadgeProps) {
  // Fewer blocks lit = higher (better) rank. #1 of 6 lights all 6; #6 of 6 lights 1.
  const confirmed = outOf - rank + 1;

  return (
    <div className={styles.credential}>
      <ConfirmStrip total={outOf} confirmed={confirmed} />
      <div className={styles.credentialText}>
        <span className={styles.credentialLabel}>{label}</span>
        <span className={styles.credentialDetail}>{detail}</span>
      </div>
    </div>
  );
}
