import type { ICPRule } from "../types";

let ruleCounter = 0;
export function newRuleId() {
  return `rule_${++ruleCounter}_${Date.now()}`;
}

export const DEFAULT_RULES: ICPRule[] = [
  {
    id: "r1",
    type: "bio_keywords",
    enabled: true,
    weight: 30,
    value: "founder,coach,creator,saas",
  },
  {
    id: "r2",
    type: "bio_negative",
    enabled: true,
    weight: 0,
    value: "fan page,not affiliated,spam",
  },
  {
    id: "r3",
    type: "exclude_private",
    enabled: true,
    weight: 0,
    value: "true",
  },
  {
    id: "r4",
    type: "follower_min",
    enabled: true,
    weight: 20,
    value: 500,
  },
  {
    id: "r5",
    type: "follower_max",
    enabled: false,
    weight: 10,
    value: 500000,
  },
  {
    id: "r6",
    type: "has_external_url",
    enabled: false,
    weight: 15,
    value: "true",
  },
  {
    id: "r7",
    type: "is_business",
    enabled: false,
    weight: 15,
    value: "true",
  },
  {
    id: "r8",
    type: "posts_min",
    enabled: true,
    weight: 15,
    value: 5,
  },
];
