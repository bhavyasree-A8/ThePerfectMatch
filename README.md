# ThePerfectMatch

**Find the job that's the perfect match for you.**

ThePerfectMatch is an AI-powered job discovery and application assistant that helps candidates find relevant opportunities, understand how well they match each role, identify skill gaps, and prepare stronger applications.

## Problem

Job seekers often struggle to find relevant opportunities across multiple platforms. Even when they find a job, understanding whether their profile fits the requirements and tailoring their application can be time-consuming.

## Proposed Solution

ThePerfectMatch aims to bring job discovery, candidate-job matching, and application preparation into one platform.

## Core Features

1. **Candidate Profile Intelligence**
   - Upload and analyze resumes.
   - Extract skills, education, projects, and experience.
   - Create an editable candidate profile.

2. **Job Discovery**
   - Discover and search job opportunities.
   - Filter by role, company, and location.

3. **Intelligent Job Matching**
   - Calculate explainable candidate-job match scores.
   - Identify matching skills and missing skills.
   - Explain why a job is recommended.

4. **Application Copilot**
   - Generate tailored resumes and cover letters.
   - Help prepare application answers.
   - Keep the candidate in control of every application.

5. **Career Assistant**
   - Explain skill gaps.
   - Recommend learning paths.
   - Help candidates improve their job readiness.

## Planned Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Vector Search | pgvector |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| AI | LLMs and embedding models |
| Testing | Pytest, Vitest, Playwright |
| Deployment | Docker and cloud hosting |

*The stack is provisional and will be finalized during architecture planning.*

## Development Principles

- Build in small, testable stages.
- Keep matching scores measurable and explainable.
- Never fabricate candidate qualifications or job requirements.
- Protect API keys and personal information.
- Require explicit user approval before submitting applications.

## Project Status

**Stage:** Initial repository setup.

Architecture, implementation, testing, and deployment will be developed incrementally.
