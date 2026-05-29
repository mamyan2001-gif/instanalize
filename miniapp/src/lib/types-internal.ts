import type { ICPConfig } from "../types";

export interface CreateJobPayload {
  target_username: string;
  icp: ICPConfig;
}
