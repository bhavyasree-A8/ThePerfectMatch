-- =============================================================================
-- ThePerfectMatch — Supabase Production Security & Storage Setup
--
-- Run this script in the Supabase SQL Editor AFTER running:
--   alembic upgrade head
-- against your Supabase PostgreSQL database.
--
-- Architecture & security model:
-- - The FastAPI backend connects to PostgreSQL using DATABASE_URL (the
--   Supabase `postgres` role, which owns these tables and has BYPASSRLS) and
--   enforces owner_id isolation in application services using verified JWTs.
-- - The FastAPI backend accesses the private `resumes` Storage bucket solely
--   via SUPABASE_SERVICE_ROLE_KEY (which bypasses Storage RLS).
-- - The Next.js frontend uses NEXT_PUBLIC_SUPABASE_ANON_KEY strictly for
--   Supabase Auth (sign-up, login, session management on `auth.*`).
-- - All application and migration tables in `public` have RLS enabled with
--   NO `anon` or `authenticated` policies, and direct table privileges for
--   `anon` and `authenticated` are revoked without altering `postgres`,
--   `service_role`, or `auth.*`.
-- - The `resumes` Storage bucket is private with NO client-access policies on
--   `storage.objects`, denying direct client reads, uploads, and deletes.
-- =============================================================================

-- 1. Enable RLS on all application and migration tables in `public` schema
ALTER TABLE IF EXISTS public.alembic_version ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.candidate_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.resume_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.saved_jobs ENABLE ROW LEVEL SECURITY;

-- 2. Drop any legacy direct-client policies on application tables (idempotent cleanup)
DROP POLICY IF EXISTS candidate_profiles_owner_select ON public.candidate_profiles;
DROP POLICY IF EXISTS candidate_profiles_owner_insert ON public.candidate_profiles;
DROP POLICY IF EXISTS candidate_profiles_owner_update ON public.candidate_profiles;
DROP POLICY IF EXISTS candidate_profiles_owner_delete ON public.candidate_profiles;

DROP POLICY IF EXISTS resume_documents_owner_select ON public.resume_documents;
DROP POLICY IF EXISTS resume_documents_owner_insert ON public.resume_documents;
DROP POLICY IF EXISTS resume_documents_owner_delete ON public.resume_documents;

DROP POLICY IF EXISTS saved_jobs_owner_select ON public.saved_jobs;
DROP POLICY IF EXISTS saved_jobs_owner_insert ON public.saved_jobs;
DROP POLICY IF EXISTS saved_jobs_owner_delete ON public.saved_jobs;

DROP POLICY IF EXISTS jobs_authenticated_read ON public.jobs;

-- 3. Revoke direct PostgREST / client SQL grants on `public` app & migration tables
--    from `anon` and `authenticated` only (preserves `postgres`, `service_role`,
--    and `auth.*` schema privileges required by FastAPI and Supabase Auth).
DO $$
DECLARE
  target_table text;
BEGIN
  FOREACH target_table IN ARRAY ARRAY[
    'public.alembic_version',
    'public.candidate_profiles',
    'public.resume_documents',
    'public.jobs',
    'public.saved_jobs'
  ]
  LOOP
    IF to_regclass(target_table) IS NOT NULL THEN
      EXECUTE format('REVOKE ALL ON TABLE %s FROM anon, authenticated', target_table);
    END IF;
  END LOOP;
END
$$;

-- 4. Create/update private 'resumes' Storage bucket (5 MB cap, PDF & DOCX only)
INSERT INTO storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
VALUES (
  'resumes',
  'resumes',
  false,
  5242880,
  ARRAY[
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
  ]
)
ON CONFLICT (id) DO UPDATE
SET
  public = false,
  file_size_limit = EXCLUDED.file_size_limit,
  allowed_mime_types = EXCLUDED.allowed_mime_types;

-- 5. Remove any direct client Storage policies on `storage.objects` for `resumes`
--    (leaves zero client policies so `anon` and `authenticated` Storage HTTP
--    requests are denied; only backend `service_role` requests can access objects).
DROP POLICY IF EXISTS resumes_bucket_owner_select ON storage.objects;
DROP POLICY IF EXISTS resumes_bucket_owner_insert ON storage.objects;
DROP POLICY IF EXISTS resumes_bucket_owner_delete ON storage.objects;

-- =============================================================================
-- 6. Safe Post-Setup Verification Queries (read-only)
-- =============================================================================

-- 6a. Inspect RLS status on all five public application and migration tables
--     Expected: rls_enabled = true, force_rls = false for all 5 rows.
SELECT
  n.nspname AS schema_name,
  c.relname AS table_name,
  c.relrowsecurity AS rls_enabled,
  c.relforcerowsecurity AS force_rls
FROM pg_catalog.pg_class AS c
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN (
    'alembic_version',
    'candidate_profiles',
    'resume_documents',
    'jobs',
    'saved_jobs'
  )
ORDER BY c.relname;

-- 6b. Inspect effective table privileges for anon, authenticated, postgres, and service_role
--     Expected: all false for anon/authenticated; true for postgres.
SELECT
  c.relname AS table_name,
  r.rolname AS role_name,
  has_table_privilege(r.oid, c.oid, 'SELECT') AS can_select,
  has_table_privilege(r.oid, c.oid, 'INSERT') AS can_insert,
  has_table_privilege(r.oid, c.oid, 'UPDATE') AS can_update,
  has_table_privilege(r.oid, c.oid, 'DELETE') AS can_delete
FROM pg_catalog.pg_class AS c
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
JOIN pg_catalog.pg_roles AS r
  ON r.rolname IN ('anon', 'authenticated', 'postgres', 'service_role')
WHERE n.nspname = 'public'
  AND c.relname IN (
    'alembic_version',
    'candidate_profiles',
    'resume_documents',
    'jobs',
    'saved_jobs'
  )
ORDER BY c.relname, r.rolname;

-- 6c. Inspect all remaining RLS policies on the five public tables
--     Expected: 0 rows.
SELECT
  schemaname,
  tablename,
  policyname,
  permissive,
  roles,
  cmd,
  qual,
  with_check
FROM pg_catalog.pg_policies
WHERE schemaname = 'public'
  AND tablename IN (
    'alembic_version',
    'candidate_profiles',
    'resume_documents',
    'jobs',
    'saved_jobs'
  )
ORDER BY tablename, policyname;

-- 6d. List ALL RLS policies on storage.objects for manual review.
--     PostgreSQL policy expressions can use functions, subqueries, or complex
--     conditions, so every returned policy must be reviewed manually to verify
--     whether it permits anon or authenticated access to the 'resumes' bucket.
--     Never assume zero filtered matches or an empty result alone proves Storage
--     security without confirming bucket privacy and policy behavior.
SELECT
  policyname,
  permissive,
  roles,
  cmd,
  qual AS using_expression,
  with_check AS with_check_expression
FROM pg_catalog.pg_policies
WHERE schemaname = 'storage'
  AND tablename = 'objects'
ORDER BY policyname;

-- 6e. Inspect private 'resumes' bucket configuration
--     Expected: public = false, file_size_limit = 5242880, PDF & DOCX MIME types only.
SELECT
  id,
  name,
  public,
  file_size_limit,
  allowed_mime_types
FROM storage.buckets
WHERE id = 'resumes';
