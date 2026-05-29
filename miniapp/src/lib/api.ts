import type { CreateJobPayload } from "./types-internal";
import type { FollowersPage, ICPConfig, JobSummary } from "../types";
import { getInitData } from "./telegram";

/** Empty = same origin (Vite dev proxy / unified deploy). Set VITE_API_URL for split hosting. */
const API_URL = (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, "") ?? "";
const REQUEST_TIMEOUT_MS = 15_000;
const UPLOAD_TIMEOUT_MS = 120_000;

async function request<T>(path: string, options: RequestInit = {}, timeoutMs = REQUEST_TIMEOUT_MS): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  const initData = getInitData();
  if (initData) headers["X-Telegram-Init-Data"] = initData;

  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...options,
      headers,
      signal: controller.signal,
    });
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      throw new Error("Request failed");
    }
    throw new Error("Request failed");
  } finally {
    window.clearTimeout(timeoutId);
  }
  if (!res.ok) {
    const err = await res.text();
    try {
      const parsed = JSON.parse(err) as { detail?: string };
      if (parsed.detail) throw new Error(parsed.detail);
    } catch (e) {
      if (e instanceof Error && e.message !== err) throw e;
    }
    throw new Error(err || res.statusText);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

async function uploadRequest<T>(path: string, form: FormData): Promise<T> {
  const headers: Record<string, string> = {};
  const initData = getInitData();
  if (initData) headers["X-Telegram-Init-Data"] = initData;

  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), UPLOAD_TIMEOUT_MS);

  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      method: "POST",
      headers,
      body: form,
      signal: controller.signal,
    });
  } catch {
    throw new Error("Upload failed — check your connection and try again.");
  } finally {
    window.clearTimeout(timeoutId);
  }

  if (!res.ok) {
    const err = await res.text();
    try {
      const parsed = JSON.parse(err) as { detail?: string };
      if (parsed.detail) throw new Error(parsed.detail);
    } catch (e) {
      if (e instanceof Error && e.message !== err) throw e;
    }
    if (res.status === 405) {
      throw new Error("Server outdated — restart the API (import endpoint missing).");
    }
    throw new Error(err.trim() || `Upload failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export function listJobs() {
  return request<JobSummary[]>("/api/jobs");
}

export function getJob(id: number) {
  return request<JobSummary>(`/api/jobs/${id}`);
}

export function deleteJob(id: number) {
  return request<void>(`/api/jobs/${id}`, { method: "DELETE" });
}

/** Demo mode only — use importJob for production */
export function createJob(target_username: string, icp: ICPConfig) {
  return request<JobSummary>("/api/jobs", {
    method: "POST",
    body: JSON.stringify({ target_username, icp } satisfies CreateJobPayload),
  });
}

export function importJob(file: File, icp: ICPConfig, accountUsername?: string) {
  const form = new FormData();
  form.append("file", file);
  form.append("icp", JSON.stringify(icp));
  if (accountUsername?.trim()) {
    form.append("account_username", accountUsername.trim().replace(/^@/, ""));
  }
  return uploadRequest<JobSummary>("/api/jobs/import", form);
}

export function getFollowers(
  jobId: number,
  params: {
    page?: number;
    page_size?: number;
    min_score?: number;
    search?: string;
    sort?: string;
  } = {}
) {
  const q = new URLSearchParams();
  if (params.page) q.set("page", String(params.page));
  if (params.page_size) q.set("page_size", String(params.page_size));
  if (params.min_score != null) q.set("min_score", String(params.min_score));
  if (params.search) q.set("search", params.search);
  if (params.sort) q.set("sort", params.sort);
  return request<FollowersPage>(`/api/jobs/${jobId}/followers?${q}`);
}

export function exportCsvUrl(jobId: number) {
  return `${API_URL}/api/jobs/${jobId}/export`;
}
