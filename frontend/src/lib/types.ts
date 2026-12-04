export interface HealthPayload {
  status: "ok" | "degraded";
  api: "ok";
  database: "ok" | "error";
  environment: string;
}

export type HealthCheckResult =
  | {
      kind: "healthy";
      payload: HealthPayload;
    }
  | {
      kind: "degraded";
      payload: HealthPayload;
      httpStatus: number;
    }
  | {
      kind: "network_error";
      message: string;
      httpStatus?: number;
    };

export interface EducationItem {
  degree: string | null;
  institution: string | null;
  dates: string | null;
  grade: string | null;
}

export interface ExperienceItem {
  organization: string | null;
  role: string | null;
  dates: string | null;
  description: string | null;
}

export interface ProjectItem {
  name: string | null;
  description: string | null;
  technologies: string[];
}

export interface CandidateProfileData {
  full_name: string | null;
  email: string | null;
  phone: string | null;
  summary: string | null;
  skills: string[];
  education: EducationItem[];
  experience: ExperienceItem[];
  projects: ProjectItem[];
  achievements: string[];
}

export type ExtractionStatus = "success" | "partial" | "failed";

export interface ResumeMetadataResponse {
  id: number;
  original_filename: string;
  file_extension: string;
  mime_type: string;
  file_size_bytes: number;
  sha256_hash: string;
  extraction_status: ExtractionStatus | string;
  extraction_warnings: string[];
  created_at: string;
}

export interface ResumeDetailResponse extends ResumeMetadataResponse {
  raw_text: string;
}

export interface CandidateProfileUpdate extends CandidateProfileData {
  active_resume_id: number | null;
}

export interface CandidateProfileResponse extends CandidateProfileData {
  id: number;
  active_resume_id: number | null;
  active_resume: ResumeMetadataResponse | null;
  created_at: string;
  updated_at: string;
}

export interface ResumeUploadResponse {
  resume: ResumeDetailResponse;
  parsed_profile: CandidateProfileData;
  saved_profile: CandidateProfileResponse;
  profile_created: boolean;
  is_duplicate: boolean;
  warnings: string[];
}

export type JobSortOption = "match_score" | "newest" | "title";
export type WorkModeOption = "remote" | "hybrid" | "onsite";
export type ExperienceLevelOption = "internship" | "entry" | "mid" | "senior";
export type VerificationStatus = "verified" | "unverified" | "demo";

export interface MatchBreakdownResponse {
  required_skills_score: number;
  preferred_skills_score: number;
  experience_score: number;
  role_relevance_score: number;
}

export interface JobMatchResponse {
  profile_available: boolean;
  match_score: number | null;
  breakdown: MatchBreakdownResponse | null;
  matched_skills: string[];
  missing_skills: string[];
  matched_preferred_skills: string[];
  estimated_experience_years: number | null;
  explanation: string[];
}

export interface JobSummaryResponse {
  id: number;
  external_id: string;
  title: string;
  company: string;
  location: string;
  work_mode: string;
  employment_type: string;
  role_category: string;
  experience_level: string;
  min_experience_years: number;
  max_experience_years: number | null;
  summary: string;
  required_skills: string[];
  preferred_skills: string[];
  external_apply_url: string;
  source_url: string;
  verification_status: VerificationStatus | string;
  verified_at: string | null;
  verification_notes: string | null;
  is_saved: boolean;
  saved_at: string | null;
  match: JobMatchResponse;
}

export interface JobDetailResponse extends JobSummaryResponse {
  description: string;
  created_at: string;
  updated_at: string;
}

export interface JobFacetsResponse {
  companies: string[];
  locations: string[];
  role_categories: string[];
  work_modes: string[];
  experience_levels: string[];
}

export interface JobListResponse {
  items: JobSummaryResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  profile_available: boolean;
  available_filters: JobFacetsResponse;
}

export interface SaveJobResponse {
  job_id: number;
  is_saved: boolean;
  saved_at: string | null;
}

export interface JobSearchParams {
  q?: string;
  role?: string;
  company?: string;
  location?: string;
  work_mode?: WorkModeOption | "";
  experience_level?: ExperienceLevelOption | "";
  skills?: string[];
  saved_only?: boolean;
  sort_by?: JobSortOption;
  page?: number;
  page_size?: number;
}
