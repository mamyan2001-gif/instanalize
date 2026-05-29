export type FlowPhaseId = "export" | "upload" | "analyze";

export type GuideStepIcon =
  | "settings"
  | "json"
  | "users"
  | "download"
  | "upload"
  | "filter"
  | "results";

export interface FlowPhase {
  id: FlowPhaseId;
  label: string;
}

export interface GuideStep {
  id: string;
  title: string;
  body: string;
  icon: GuideStepIcon;
}

export const FLOW_PHASES: FlowPhase[] = [
  { id: "export", label: "Export" },
  { id: "upload", label: "Upload" },
  { id: "analyze", label: "Analyze" },
];

export const GUIDE_BY_PHASE: Record<FlowPhaseId, GuideStep[]> = {
  export: [
    {
      id: "open",
      title: "Open download",
      body: "Instagram → Accounts Center → Download your information",
      icon: "settings",
    },
    {
      id: "format",
      title: "JSON format",
      body: "Format: JSON",
      icon: "json",
    },
    {
      id: "connections",
      title: "Followers data",
      body: "Connections: Followers and following",
      icon: "users",
    },
    {
      id: "file",
      title: "Download .zip",
      body: "Download the .zip when Meta notifies you",
      icon: "download",
    },
  ],
  upload: [
    {
      id: "pick",
      title: "Choose file",
      body: "Analyze → Upload → select the .zip",
      icon: "upload",
    },
  ],
  analyze: [
    {
      id: "rules",
      title: "Set filters",
      body: "Username contains / exclude",
      icon: "filter",
    },
    {
      id: "run",
      title: "Run",
      body: "Review → Analyze",
      icon: "results",
    },
  ],
};
