export type RuleType =
  | "username_keywords"
  | "username_negative"
  | "bio_keywords"
  | "bio_negative"
  | "bio_hashtag"
  | "bio_mention"
  | "follower_min"
  | "follower_max"
  | "posts_min"
  | "has_external_url"
  | "is_business"
  | "is_verified"
  | "exclude_private"
  | "business_category";

export interface ICPRule {
  id: string;
  type: RuleType;
  enabled: boolean;
  weight: number;
  value: string | number | boolean;
}

export interface ICPConfig {
  rules: ICPRule[];
  match_threshold: number;
}

export interface JobSummary {
  id: number;
  target_username: string;
  status: string;
  progress: number;
  total_followers: number;
  match_threshold: number;
  matched_count: number;
  matched_percent: number;
  buckets: Record<string, number>;
  error_message?: string | null;
}

export interface Follower {
  id: number;
  username: string;
  full_name: string | null;
  profile_pic_url: string | null;
  bio: string | null;
  follower_count: number;
  following_count: number;
  post_count: number;
  is_business: boolean;
  external_url: string | null;
  is_verified: boolean;
  is_private: boolean;
  business_category: string | null;
  score: number;
  excluded: boolean;
}

export interface FollowersPage {
  items: Follower[];
  total: number;
  page: number;
  page_size: number;
}
