import { motion } from "framer-motion";
import type { Follower } from "../types";
import { Avatar } from "./Avatar";
import { ScoreBadge } from "./ScoreBadge";
import styles from "./FollowerRow.module.css";

export function FollowerRow({ follower, index }: { follower: Follower; index: number }) {
  return (
    <motion.li
      className={styles.row}
      initial={{ opacity: 0, x: -12 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: Math.min(index * 0.03, 0.4) }}
    >
      <Avatar src={follower.profile_pic_url} username={follower.username} size={48} />
      <div className={styles.info}>
        <div className={styles.nameRow}>
          <span className={styles.username}>@{follower.username}</span>
          {follower.is_verified && <span className={styles.badgeVerified}>✓</span>}
        </div>
        {follower.full_name && <span className={styles.name}>{follower.full_name}</span>}
        <div className={styles.meta}>
          <span>{follower.follower_count.toLocaleString()} followers</span>
          {follower.post_count > 0 && <span>{follower.post_count} posts</span>}
          {follower.is_business && <span className={styles.badgeBiz}>Business</span>}
        </div>
        {follower.business_category && (
          <span className={styles.category}>{follower.business_category}</span>
        )}
        {follower.bio && <p className={styles.bio}>{follower.bio}</p>}
      </div>
      <ScoreBadge score={follower.score} />
    </motion.li>
  );
}
