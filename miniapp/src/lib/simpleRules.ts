import type { ICPRule } from "../types";
import { newRuleId } from "./defaultIcp";

/** User-friendly form — converted to ICPRule[] for the API */
export interface SimpleProfileRules {
  usernameKeywords: string;
  usernameExclude: string;
  matchThreshold: number;
}

export const DEFAULT_SIMPLE_RULES: SimpleProfileRules = {
  usernameKeywords: "founder, coach, creator, business, studio",
  usernameExclude: "fan, spam, official, giveaway",
  matchThreshold: 70,
};

const MATCH_PRESETS = [
  { label: "Open", value: 50 },
  { label: "Balanced", value: 70 },
  { label: "Strict", value: 85 },
] as const;

export { MATCH_PRESETS };

export function simpleRulesToIcp(simple: SimpleProfileRules): ICPRule[] {
  return [
    {
      id: "simple_username_keywords",
      type: "username_keywords",
      enabled: simple.usernameKeywords.trim().length > 0,
      weight: 40,
      value: simple.usernameKeywords.trim(),
    },
    {
      id: "simple_username_negative",
      type: "username_negative",
      enabled: simple.usernameExclude.trim().length > 0,
      weight: 0,
      value: simple.usernameExclude.trim(),
    },
  ];
}

export function icpToSimpleRules(rules: ICPRule[], threshold: number): SimpleProfileRules {
  const find = (type: ICPRule["type"]) => rules.find((r) => r.type === type);

  const kw =
    find("username_keywords") ??
    find("bio_keywords");
  const neg =
    find("username_negative") ??
    find("bio_negative");

  return {
    usernameKeywords: kw?.enabled ? String(kw.value) : "",
    usernameExclude: neg?.enabled ? String(neg.value) : "",
    matchThreshold: threshold,
  };
}

export function createEmptySimpleRule(): ICPRule {
  return {
    id: newRuleId(),
    type: "username_keywords",
    enabled: true,
    weight: 10,
    value: "",
  };
}
