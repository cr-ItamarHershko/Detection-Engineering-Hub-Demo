// Shared types matching backend Pydantic schemas

export type ReleaseType = "sprint" | "hot_fix";
export type ReleaseStatus = "draft" | "pending_publish" | "published" | "failed";
export type RuleFormat = "json" | "yara" | "sigma";

export interface ReleaseItem {
  id: number;
  rule_name: string;
  rule_format: RuleFormat;
  file_path: string | null;
  content_hash: string | null;
  change_type: string | null;
  selected: boolean;
  metadata: Record<string, unknown>;
}

export interface PublishConfirmation {
  id: number;
  release_id: number;
  commit_hash: string;
  confirmed_by: string;
  verified: boolean;
  verification_details: Record<string, unknown>;
  confirmed_at: string;
}

export interface Release {
  id: number;
  version: string;
  release_type: ReleaseType;
  status: ReleaseStatus;
  engine_id: number | null;
  repository_id: number | null;
  created_by: string | null;
  description: string | null;
  package_metadata: Record<string, unknown>;
  suggested_commit_message: string | null;
  git_instructions: string | null;
  ai_summary: string | null;
  jira_epic_key: string | null;
  jira_epic_url: string | null;
  jira_epic_title: string | null;
  created_at: string;
  updated_at: string;
  items: ReleaseItem[];
  publish_confirmation: PublishConfirmation | null;
}

export interface ReleaseSummary {
  id: number;
  version: string;
  release_type: ReleaseType;
  status: ReleaseStatus;
  created_by: string | null;
  created_at: string;
  item_count: number;
  jira_epic_key: string | null;
}

export interface UploadResult {
  filename: string;
  format: RuleFormat;
  rules_found: number;
  rules: ParsedRule[];
  validation_errors: string[];
  validation_warnings: string[];
}

export interface ParsedRule {
  rule_name: string;
  file_path: string;
  content_hash: string;
  metadata: Record<string, unknown>;
}

export interface MultiUploadResult {
  files: UploadResult[];
  total_rules: number;
}

export interface CompareResult {
  release_a: ReleaseSummary;
  release_b: ReleaseSummary;
  added: ReleaseItem[];
  removed: ReleaseItem[];
  modified: Array<{
    rule_name: string;
    old_hash: string;
    new_hash: string;
    format: string | null;
  }>;
  summary: string;
}

export interface CommitVerificationRequest {
  commit_hash: string;
  confirmed_by: string;
}

export interface CommitVerificationResult {
  verified: boolean;
  commit_hash: string;
  details: Record<string, unknown>;
}

export interface Engine {
  id: number;
  name: string;
  description: string | null;
  supported_formats: string[];
}

export interface Repository {
  id: number;
  name: string;
  url: string | null;
  engine_id: number | null;
  default_branch: string;
}
