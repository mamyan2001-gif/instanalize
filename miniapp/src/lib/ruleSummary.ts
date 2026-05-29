import type { SimpleProfileRules } from "./simpleRules";

export function summarizeRules(rules: SimpleProfileRules): string[] {
  const lines: string[] = [];

  if (rules.usernameKeywords.trim()) {
    lines.push(`Contains: ${rules.usernameKeywords.trim()}`);
  }
  if (rules.usernameExclude.trim()) {
    lines.push(`Exclude: ${rules.usernameExclude.trim()}`);
  }

  lines.push(`Threshold: ${rules.matchThreshold}+`);

  return lines.length > 1 ? lines : ["No filters"];
}
