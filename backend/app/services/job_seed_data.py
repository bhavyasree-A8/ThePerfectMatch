from typing import TypedDict


class CuratedJobSeed(TypedDict):
    external_id: str
    title: str
    company: str
    location: str
    work_mode: str
    employment_type: str
    role_category: str
    experience_level: str
    min_experience_years: int
    max_experience_years: int | None
    summary: str
    description: str
    required_skills: list[str]
    preferred_skills: list[str]
    external_apply_url: str
    source_url: str
    verification_status: str
    verified_at: str | None
    verification_notes: str


_DEMO_NOTE = (
    "Curated demo listing for beta matching evaluation; verify live openings on the "
    "official company careers page."
)


CURATED_JOBS: list[CuratedJobSeed] = [
    {
        "external_id": "stripe-backend-engineer-payments",
        "title": "Backend Software Engineer, Payments API",
        "company": "Stripe",
        "location": "San Francisco, CA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build reliable, low-latency payment processing APIs and ledger services.",
        "description": (
            "Design, build, and operate fault-tolerant backend services for global payment "
            "processing. Work with PostgreSQL, distributed queues, idempotency guarantees, "
            "and automated test suites."
        ),
        "required_skills": ["Python", "SQL", "PostgreSQL", "REST APIs", "Distributed Systems"],
        "preferred_skills": ["Go", "Docker", "Kubernetes", "Redis", "Observability"],
        "external_apply_url": "https://stripe.com/jobs/search",
        "source_url": "https://stripe.com/jobs/search",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "supabase-backend-python-platform",
        "title": "Backend Engineer, Developer Platform",
        "company": "Supabase",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Develop PostgreSQL-backed developer APIs, auth tooling, and storage workflows.",
        "description": (
            "Build scalable APIs and database services around PostgreSQL, Row-Level Security, "
            "JWT authentication, and object storage."
        ),
        "required_skills": ["PostgreSQL", "Python", "REST APIs", "JWT", "Docker"],
        "preferred_skills": ["FastAPI", "TypeScript", "SQLAlchemy", "Linux", "AWS"],
        "external_apply_url": "https://supabase.com/careers",
        "source_url": "https://supabase.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "vercel-frontend-nextjs-platform",
        "title": "Frontend Software Engineer, Next.js Dashboard",
        "company": "Vercel",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "frontend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": (
            "Craft fast, accessible developer interfaces using React, Next.js, and TypeScript."
        ),
        "description": (
            "Build responsive dashboard workflows, streaming UI states, and design system "
            "components with strict TypeScript and modern CSS."
        ),
        "required_skills": ["TypeScript", "React", "Next.js", "Tailwind CSS", "HTML", "CSS"],
        "preferred_skills": ["Accessibility", "Playwright", "GraphQL", "Performance Tuning"],
        "external_apply_url": "https://vercel.com/careers",
        "source_url": "https://vercel.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "linear-fullstack-product-engineer",
        "title": "Full-Stack Product Engineer",
        "company": "Linear",
        "location": "Remote (US/EU)",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "senior",
        "min_experience_years": 4,
        "max_experience_years": 8,
        "summary": "Own end-to-end product features from TypeScript UI to PostgreSQL sync engines.",
        "description": (
            "Collaborate closely with design to ship high-craft software planning tools, "
            "optimistic client state, and resilient backend APIs."
        ),
        "required_skills": ["TypeScript", "React", "Node.js", "PostgreSQL", "GraphQL"],
        "preferred_skills": ["Next.js", "CSS", "WebSockets", "Redis"],
        "external_apply_url": "https://linear.app/careers",
        "source_url": "https://linear.app/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "cloudflare-systems-backend-edge",
        "title": "Systems & Backend Engineer, Edge Services",
        "company": "Cloudflare",
        "location": "Austin, TX",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 3,
        "max_experience_years": 6,
        "summary": "Build high-throughput edge control plane services and APIs.",
        "description": (
            "Develop reliable APIs, telemetry pipelines, and distributed configuration services "
            "for global edge networks."
        ),
        "required_skills": ["Go", "Python", "Linux", "Networking", "REST APIs"],
        "preferred_skills": ["Rust", "Kubernetes", "PostgreSQL", "Terraform"],
        "external_apply_url": "https://www.cloudflare.com/careers/jobs/",
        "source_url": "https://www.cloudflare.com/careers/jobs/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "datadog-devops-observability-engineer",
        "title": "Site Reliability & Cloud Infrastructure Engineer",
        "company": "Datadog",
        "location": "New York, NY",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "devops_cloud",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Automate Kubernetes clusters, CI/CD pipelines, and large-scale observability.",
        "description": (
            "Manage multi-region cloud infrastructure using Terraform, Kubernetes, and Python "
            "automation tooling with strong SLO monitoring."
        ),
        "required_skills": ["Kubernetes", "Docker", "AWS", "Terraform", "Python", "Linux"],
        "preferred_skills": ["Go", "CI/CD", "Prometheus", "GitHub Actions"],
        "external_apply_url": "https://careers.datadoghq.com/",
        "source_url": "https://careers.datadoghq.com/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "figma-frontend-design-systems",
        "title": "Frontend Engineer, Design Systems",
        "company": "Figma",
        "location": "San Francisco, CA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "frontend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build accessible, reusable UI primitives and collaboration experiences.",
        "description": (
            "Partner with product designers to create keyboard-accessible React components, "
            "stateful editors, and visual regression test suites."
        ),
        "required_skills": ["TypeScript", "React", "CSS", "Accessibility", "JavaScript"],
        "preferred_skills": ["Next.js", "WebGL", "Testing Library", "Tailwind CSS"],
        "external_apply_url": "https://www.figma.com/careers/",
        "source_url": "https://www.figma.com/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "notion-fullstack-ai-workspace",
        "title": "Full-Stack Software Engineer, Workspace Intelligence",
        "company": "Notion",
        "location": "San Francisco, CA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "mid",
        "min_experience_years": 3,
        "max_experience_years": 6,
        "summary": "Integrate document search, structured workflows, and AI features into Notion.",
        "description": (
            "Build full-stack TypeScript and Python/Node services powering collaborative "
            "knowledge bases, search indexing, and assistant workflows."
        ),
        "required_skills": ["TypeScript", "React", "Node.js", "SQL", "PostgreSQL"],
        "preferred_skills": ["Python", "Next.js", "Redis", "Elasticsearch"],
        "external_apply_url": "https://www.notion.so/careers",
        "source_url": "https://www.notion.so/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "anthropic-python-backend-evals",
        "title": "Software Engineer, Evaluation & Safety Infrastructure",
        "company": "Anthropic",
        "location": "San Francisco, CA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "data_ml",
        "experience_level": "senior",
        "min_experience_years": 4,
        "max_experience_years": 9,
        "summary": "Build deterministic evaluation harnesses and Python backend services for AI.",
        "description": (
            "Architect reproducible evaluation pipelines, API services, and structured data "
            "analysis tools in Python and TypeScript."
        ),
        "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Pytest"],
        "preferred_skills": ["TypeScript", "React", "Kubernetes", "GCP"],
        "external_apply_url": "https://www.anthropic.com/careers",
        "source_url": "https://www.anthropic.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "postman-backend-api-platform",
        "title": "Software Engineer, Backend API Platform",
        "company": "Postman",
        "location": "Bengaluru, India",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "entry",
        "min_experience_years": 0,
        "max_experience_years": 2,
        "summary": "Develop API testing, schema validation, and developer collaboration services.",
        "description": (
            "Work on microservices supporting API collections, authentication testing, "
            "and workspace permissions."
        ),
        "required_skills": ["Node.js", "TypeScript", "REST APIs", "SQL", "Git"],
        "preferred_skills": ["Python", "Docker", "PostgreSQL", "AWS"],
        "external_apply_url": "https://www.postman.com/company/careers/",
        "source_url": "https://www.postman.com/company/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "gitlab-backend-python-ai-assist",
        "title": "Backend Engineer, Developer Workflow Automation",
        "company": "GitLab",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build scalable CI/CD and code review workflow backends in a remote team.",
        "description": (
            "Design APIs, asynchronous workers, and database migrations for enterprise "
            "software delivery workflows."
        ),
        "required_skills": ["Python", "PostgreSQL", "REST APIs", "Git", "CI/CD"],
        "preferred_skills": ["FastAPI", "Go", "Docker", "Redis", "Kubernetes"],
        "external_apply_url": "https://about.gitlab.com/jobs/",
        "source_url": "https://about.gitlab.com/jobs/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "mongodb-data-engineer-analytics",
        "title": "Data Engineer, Product Analytics Pipelines",
        "company": "MongoDB",
        "location": "New York, NY",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "data_ml",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build reliable ETL pipelines and analytical data models for product insights.",
        "description": (
            "Develop Python and SQL data workflows, orchestrate scheduled jobs, and ensure "
            "data quality across analytical warehouses."
        ),
        "required_skills": ["Python", "SQL", "Apache Spark", "Airflow", "AWS"],
        "preferred_skills": ["dbt", "PostgreSQL", "Docker", "Terraform"],
        "external_apply_url": "https://www.mongodb.com/company/careers",
        "source_url": "https://www.mongodb.com/company/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "elastic-ml-search-engineer",
        "title": "Machine Learning Engineer, Search & Relevance",
        "company": "Elastic",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "data_ml",
        "experience_level": "mid",
        "min_experience_years": 3,
        "max_experience_years": 7,
        "summary": "Improve hybrid semantic and lexical ranking algorithms for enterprise search.",
        "description": (
            "Evaluate retrieval quality, build vector and BM25 scoring features, and deploy "
            "explainable ranking pipelines in Python."
        ),
        "required_skills": ["Python", "Machine Learning", "NLP", "SQL", "PyTorch"],
        "preferred_skills": ["FastAPI", "Docker", "Elasticsearch", "Scikit-learn"],
        "external_apply_url": "https://www.elastic.co/about/careers",
        "source_url": "https://www.elastic.co/about/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "shopify-backend-intern",
        "title": "Backend Engineering Intern",
        "company": "Shopify",
        "location": "Toronto, Canada",
        "work_mode": "remote",
        "employment_type": "internship",
        "role_category": "backend",
        "experience_level": "internship",
        "min_experience_years": 0,
        "max_experience_years": 1,
        "summary": "Collaborate with mentors to build commerce APIs, tests, and data migrations.",
        "description": (
            "Join a product engineering team to ship backend endpoints, write automated tests, "
            "and learn production observability practices."
        ),
        "required_skills": ["Python", "SQL", "Git", "REST APIs"],
        "preferred_skills": ["Docker", "PostgreSQL", "Pytest", "GraphQL"],
        "external_apply_url": "https://www.shopify.com/careers",
        "source_url": "https://www.shopify.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "atlassian-fullstack-entry-jira",
        "title": "Associate Full-Stack Software Engineer",
        "company": "Atlassian",
        "location": "Bengaluru, India",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "entry",
        "min_experience_years": 0,
        "max_experience_years": 2,
        "summary": "Build collaborative issue-tracking workflows with React, TypeScript, and APIs.",
        "description": (
            "Contribute to front-end experiences and backend services with thorough unit and "
            "integration testing."
        ),
        "required_skills": ["TypeScript", "React", "JavaScript", "REST APIs", "SQL"],
        "preferred_skills": ["Java", "Python", "Docker", "PostgreSQL"],
        "external_apply_url": "https://www.atlassian.com/company/careers",
        "source_url": "https://www.atlassian.com/company/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "canva-frontend-entry-editor",
        "title": "Frontend Software Engineer (Early Career)",
        "company": "Canva",
        "location": "Sydney, Australia",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "frontend",
        "experience_level": "entry",
        "min_experience_years": 0,
        "max_experience_years": 2,
        "summary": "Create smooth web UI interactions and reusable TypeScript components.",
        "description": (
            "Work alongside product designers to build intuitive templates, onboarding flows, "
            "and accessible UI components."
        ),
        "required_skills": ["TypeScript", "React", "HTML", "CSS", "JavaScript"],
        "preferred_skills": ["Next.js", "Tailwind CSS", "Playwright", "Accessibility"],
        "external_apply_url": "https://www.canva.com/careers/",
        "source_url": "https://www.canva.com/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "grafana-go-backend-telemetry",
        "title": "Software Engineer, Observability Backend",
        "company": "Grafana Labs",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Build open-source metrics, logs, and tracing ingestion pipelines.",
        "description": (
            "Develop high-performance Go and Python services, optimize time-series queries, "
            "and maintain Kubernetes deployment charts."
        ),
        "required_skills": ["Go", "Kubernetes", "Docker", "Prometheus", "SQL"],
        "preferred_skills": ["Python", "Linux", "AWS", "Terraform"],
        "external_apply_url": "https://grafana.com/about/careers/",
        "source_url": "https://grafana.com/about/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "sentry-fullstack-python-react",
        "title": "Full-Stack Software Engineer, Error Monitoring",
        "company": "Sentry",
        "location": "San Francisco, CA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Ship developer diagnostic tools using Python, Django/FastAPI, and React.",
        "description": (
            "Build full-stack performance monitoring views, issue grouping heuristics, and "
            "PostgreSQL-backed alerting rules."
        ),
        "required_skills": ["Python", "TypeScript", "React", "PostgreSQL", "SQL"],
        "preferred_skills": ["FastAPI", "Django", "Docker", "Redis"],
        "external_apply_url": "https://sentry.io/careers/",
        "source_url": "https://sentry.io/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "huggingface-ml-engineer-open-models",
        "title": "Machine Learning Engineer, Inference & Tooling",
        "company": "Hugging Face",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "data_ml",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Build Python libraries, model evaluation scripts, and FastAPI inference tools.",
        "description": (
            "Develop open-source ML tooling in Python and PyTorch, optimize model serving, "
            "and support reproducible benchmarks."
        ),
        "required_skills": ["Python", "PyTorch", "Machine Learning", "NLP", "Docker"],
        "preferred_skills": ["FastAPI", "TypeScript", "Linux", "Git"],
        "external_apply_url": "https://huggingface.co/jobs",
        "source_url": "https://huggingface.co/jobs",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "datadog-qa-automation-engineer",
        "title": "Software Engineer in Test (QA Automation)",
        "company": "Datadog",
        "location": "London, UK",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "qa_security",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Design end-to-end Playwright and Pytest automation frameworks for web apps.",
        "description": (
            "Partner with product teams to prevent regressions across APIs and web dashboards "
            "using CI-integrated automated test suites."
        ),
        "required_skills": ["Python", "Pytest", "Playwright", "TypeScript", "CI/CD"],
        "preferred_skills": ["Docker", "REST APIs", "GitHub Actions", "SQL"],
        "external_apply_url": "https://careers.datadoghq.com/",
        "source_url": "https://careers.datadoghq.com/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "auth0-security-engineer-identity",
        "title": "Application Security Engineer, Identity Platform",
        "company": "Okta / Auth0",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "qa_security",
        "experience_level": "senior",
        "min_experience_years": 4,
        "max_experience_years": 8,
        "summary": "Harden OAuth2/OIDC flows, JWT verification, and tenant isolation controls.",
        "description": (
            "Conduct threat modeling, secure code reviews, and automated security testing for "
            "authentication and authorization services."
        ),
        "required_skills": ["Security", "JWT", "OAuth", "Python", "TypeScript"],
        "preferred_skills": ["AWS", "Docker", "PostgreSQL", "Linux"],
        "external_apply_url": "https://www.okta.com/company/careers/",
        "source_url": "https://www.okta.com/company/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "airbnb-fullstack-booking-experience",
        "title": "Full-Stack Software Engineer, Guest Experience",
        "company": "Airbnb",
        "location": "Seattle, WA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "mid",
        "min_experience_years": 3,
        "max_experience_years": 6,
        "summary": (
            "Build reliable search, filtering, and booking experiences across web platforms."
        ),
        "description": (
            "Develop accessible React/TypeScript frontends backed by scalable APIs, strong "
            "experimentation telemetry, and relational databases."
        ),
        "required_skills": ["TypeScript", "React", "Next.js", "Java", "SQL"],
        "preferred_skills": ["GraphQL", "Python", "CSS", "Playwright"],
        "external_apply_url": "https://careers.airbnb.com/",
        "source_url": "https://careers.airbnb.com/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "reddit-backend-python-feeds",
        "title": "Backend Software Engineer, Content & Discovery",
        "company": "Reddit",
        "location": "Remote (US)",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Scale Python and Go microservices powering search and personalized feeds.",
        "description": (
            "Build low-latency ranking services, caching layers, and clean REST/gRPC APIs "
            "serving millions of requests."
        ),
        "required_skills": ["Python", "Go", "PostgreSQL", "Redis", "REST APIs"],
        "preferred_skills": ["Kubernetes", "Docker", "AWS", "Kafka"],
        "external_apply_url": "https://www.redditinc.com/careers",
        "source_url": "https://www.redditinc.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "razorpay-backend-fintech-entry",
        "title": "Software Development Engineer I (Backend)",
        "company": "Razorpay",
        "location": "Bengaluru, India",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "entry",
        "min_experience_years": 0,
        "max_experience_years": 2,
        "summary": "Build reliable payment APIs, webhook processors, and merchant dashboards.",
        "description": (
            "Develop well-tested backend services using Python or Go with PostgreSQL/MySQL "
            "and containerized deployments."
        ),
        "required_skills": ["Python", "SQL", "REST APIs", "Git", "Docker"],
        "preferred_skills": ["Go", "PostgreSQL", "Redis", "AWS"],
        "external_apply_url": "https://razorpay.com/jobs/",
        "source_url": "https://razorpay.com/jobs/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "zerodha-fullstack-fintech-web",
        "title": "Full-Stack Developer, Trading & Portfolio Tools",
        "company": "Zerodha",
        "location": "Bengaluru, India",
        "work_mode": "onsite",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build lightweight, high-reliability web apps and APIs for retail investors.",
        "description": (
            "Work across TypeScript/Vue or React frontends and Go/Python backend services "
            "backed by PostgreSQL."
        ),
        "required_skills": ["Python", "PostgreSQL", "TypeScript", "JavaScript", "REST APIs"],
        "preferred_skills": ["Go", "React", "Linux", "Redis"],
        "external_apply_url": "https://zerodha.com/careers/",
        "source_url": "https://zerodha.com/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "twilio-backend-messaging-apis",
        "title": "Software Engineer, Messaging Platform APIs",
        "company": "Twilio",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Maintain high-availability REST APIs and asynchronous delivery workers.",
        "description": (
            "Design resilient backend endpoints, rate-limiting logic, and observability "
            "dashboards in cloud environments."
        ),
        "required_skills": ["Python", "Java", "REST APIs", "AWS", "SQL"],
        "preferred_skills": ["FastAPI", "Docker", "Kubernetes", "Kafka"],
        "external_apply_url": "https://www.twilio.com/en-us/company/jobs",
        "source_url": "https://www.twilio.com/en-us/company/jobs",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "hashicorp-devops-terraform-cloud",
        "title": "Cloud Infrastructure Engineer, Terraform Platform",
        "company": "HashiCorp",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "devops_cloud",
        "experience_level": "senior",
        "min_experience_years": 4,
        "max_experience_years": 8,
        "summary": "Build multi-cloud provisioning engines and secure runner infrastructure.",
        "description": (
            "Architect Go services, Terraform providers, and Kubernetes orchestration pipelines "
            "for enterprise infrastructure automation."
        ),
        "required_skills": ["Terraform", "Go", "AWS", "Kubernetes", "Docker", "Linux"],
        "preferred_skills": ["GCP", "Azure", "Python", "CI/CD"],
        "external_apply_url": "https://www.hashicorp.com/careers",
        "source_url": "https://www.hashicorp.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "duolingo-mobile-ios-android",
        "title": "Mobile Software Engineer, Learning Experience",
        "company": "Duolingo",
        "location": "Pittsburgh, PA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "mobile",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": (
            "Build engaging, fast mobile lessons and streak mechanics for millions of learners."
        ),
        "description": (
            "Develop native mobile features in Swift or Kotlin with clean REST API integration "
            "and A/B experimentation."
        ),
        "required_skills": ["Swift", "Kotlin", "Mobile Development", "REST APIs", "Git"],
        "preferred_skills": ["React Native", "TypeScript", "Python", "SQL"],
        "external_apply_url": "https://careers.duolingo.com/",
        "source_url": "https://careers.duolingo.com/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "expo-mobile-react-native-tooling",
        "title": "Software Engineer, React Native Developer Tools",
        "company": "Expo",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "mobile",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Advance cross-platform React Native build tools, SDKs, and web dashboards.",
        "description": (
            "Work on TypeScript CLI tooling, React Native runtime modules, and Next.js cloud "
            "build dashboards."
        ),
        "required_skills": ["TypeScript", "React Native", "React", "Node.js", "Git"],
        "preferred_skills": ["Next.js", "Swift", "Kotlin", "Docker"],
        "external_apply_url": "https://expo.dev/careers",
        "source_url": "https://expo.dev/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "render-devops-cloud-platform",
        "title": "Platform Infrastructure Engineer",
        "company": "Render",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "devops_cloud",
        "experience_level": "mid",
        "min_experience_years": 3,
        "max_experience_years": 6,
        "summary": "Scale container scheduling, managed PostgreSQL, and zero-downtime deploys.",
        "description": (
            "Build cloud control-plane services in Go and Python, manage Kubernetes clusters, "
            "and improve build/deploy reliability."
        ),
        "required_skills": ["Docker", "Kubernetes", "PostgreSQL", "Go", "Linux"],
        "preferred_skills": ["Python", "Terraform", "AWS", "CI/CD"],
        "external_apply_url": "https://render.com/careers",
        "source_url": "https://render.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "replit-product-engineer-ai-ide",
        "title": "Product Engineer, Collaborative AI Workspace",
        "company": "Replit",
        "location": "Foster City, CA",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "product_engineering",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Ship end-to-end developer productivity features with TypeScript and Python.",
        "description": (
            "Build fast browser-based coding workflows, live preview sandboxes, and AI-assisted "
            "debugging interfaces."
        ),
        "required_skills": ["TypeScript", "React", "Next.js", "Python", "Node.js"],
        "preferred_skills": ["PostgreSQL", "Docker", "WebSockets", "Tailwind CSS"],
        "external_apply_url": "https://replit.com/site/careers",
        "source_url": "https://replit.com/site/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "posthog-product-engineer-analytics",
        "title": "Product Engineer (Full-Stack Python & TypeScript)",
        "company": "PostHog",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "product_engineering",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Own open-source product analytics and feature-flag capabilities end to end.",
        "description": (
            "Build customer-facing React/TypeScript analytics UIs and high-throughput Python "
            "backend APIs with SQL data stores."
        ),
        "required_skills": ["Python", "TypeScript", "React", "SQL", "PostgreSQL"],
        "preferred_skills": ["Docker", "ClickHouse", "Django", "Tailwind CSS"],
        "external_apply_url": "https://posthog.com/careers",
        "source_url": "https://posthog.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "dbt-labs-data-engineer-intern",
        "title": "Data & Analytics Engineering Intern",
        "company": "dbt Labs",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "internship",
        "role_category": "data_ml",
        "experience_level": "internship",
        "min_experience_years": 0,
        "max_experience_years": 1,
        "summary": "Support SQL transformation tooling, Python CLI features, and data tests.",
        "description": (
            "Work with experienced analytics engineers to write tested SQL models, Python "
            "utilities, and documentation."
        ),
        "required_skills": ["SQL", "Python", "Git"],
        "preferred_skills": ["dbt", "PostgreSQL", "Pytest", "Docker"],
        "external_apply_url": "https://www.getdbt.com/about/careers",
        "source_url": "https://www.getdbt.com/about/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "vercel-frontend-intern",
        "title": "Frontend Engineering Intern",
        "company": "Vercel",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "internship",
        "role_category": "frontend",
        "experience_level": "internship",
        "min_experience_years": 0,
        "max_experience_years": 1,
        "summary": "Build Next.js UI components, documentation tools, and automated UI tests.",
        "description": (
            "Collaborate with frontend engineers on React/TypeScript UI workflows, Tailwind "
            "styling, and accessibility checks."
        ),
        "required_skills": ["TypeScript", "React", "Next.js", "Tailwind CSS", "Git"],
        "preferred_skills": ["HTML", "CSS", "Playwright"],
        "external_apply_url": "https://vercel.com/careers",
        "source_url": "https://vercel.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "palantir-backend-java-python",
        "title": "Forward Deployed / Backend Software Engineer",
        "company": "Palantir",
        "location": "London, UK",
        "work_mode": "onsite",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "entry",
        "min_experience_years": 0,
        "max_experience_years": 3,
        "summary": (
            "Build data integration pipelines and operational backends for enterprise teams."
        ),
        "description": (
            "Develop data-intensive services in Python and Java/TypeScript, solve complex "
            "schema integration problems, and ship production workflows."
        ),
        "required_skills": ["Python", "Java", "SQL", "REST APIs", "Git"],
        "preferred_skills": ["TypeScript", "React", "Docker", "Spark"],
        "external_apply_url": "https://www.palantir.com/careers/",
        "source_url": "https://www.palantir.com/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "snyk-security-python-scanner",
        "title": "Backend Engineer, Vulnerability Analysis",
        "company": "Snyk",
        "location": "London, UK",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "qa_security",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build static analysis and dependency scanning engines for developer security.",
        "description": (
            "Develop TypeScript and Python analyzers, maintain high-precision vulnerability "
            "databases, and deploy cloud-native APIs."
        ),
        "required_skills": ["Python", "TypeScript", "Security", "Docker", "REST APIs"],
        "preferred_skills": ["Go", "Kubernetes", "PostgreSQL", "CI/CD"],
        "external_apply_url": "https://snyk.io/careers/",
        "source_url": "https://snyk.io/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "mistral-ai-ml-platform-engineer",
        "title": "AI Platform Backend Engineer",
        "company": "Mistral AI",
        "location": "Paris, France",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "data_ml",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 6,
        "summary": "Build low-latency inference APIs, usage metering, and Python SDK tooling.",
        "description": (
            "Design FastAPI/Python backend services, PostgreSQL persistence, and containerized "
            "GPU orchestration pipelines."
        ),
        "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes"],
        "preferred_skills": ["PyTorch", "Redis", "TypeScript", "Prometheus"],
        "external_apply_url": "https://mistral.ai/careers/",
        "source_url": "https://mistral.ai/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "confluent-distributed-systems-senior",
        "title": "Senior Backend Engineer, Event Streaming",
        "company": "Confluent",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "backend",
        "experience_level": "senior",
        "min_experience_years": 5,
        "max_experience_years": 10,
        "summary": "Architect managed Kafka control planes and multi-tenant streaming APIs.",
        "description": (
            "Lead architecture for distributed event pipelines, automated failover, and "
            "cloud-native Kubernetes operators."
        ),
        "required_skills": ["Java", "Go", "Kafka", "Kubernetes", "Distributed Systems"],
        "preferred_skills": ["AWS", "Terraform", "Python", "Docker"],
        "external_apply_url": "https://www.confluent.io/careers/",
        "source_url": "https://www.confluent.io/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "postman-frontend-design-engineer",
        "title": "Frontend Engineer, API Client Workspace",
        "company": "Postman",
        "location": "Bengaluru, India",
        "work_mode": "hybrid",
        "employment_type": "full_time",
        "role_category": "frontend",
        "experience_level": "mid",
        "min_experience_years": 2,
        "max_experience_years": 5,
        "summary": "Build responsive web editors and developer collaboration views in React.",
        "description": (
            "Optimize large-state React/TypeScript applications, build accessible forms and "
            "tables, and maintain thorough frontend test coverage."
        ),
        "required_skills": ["TypeScript", "React", "JavaScript", "CSS", "REST APIs"],
        "preferred_skills": ["Next.js", "Tailwind CSS", "Playwright", "GraphQL"],
        "external_apply_url": "https://www.postman.com/company/careers/",
        "source_url": "https://www.postman.com/company/careers/",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
    {
        "external_id": "tailscale-fullstack-developer-console",
        "title": "Full-Stack Engineer, Admin Console & Auth",
        "company": "Tailscale",
        "location": "Remote",
        "work_mode": "remote",
        "employment_type": "full_time",
        "role_category": "fullstack",
        "experience_level": "mid",
        "min_experience_years": 3,
        "max_experience_years": 7,
        "summary": "Build clear, trustworthy security and access-control web consoles.",
        "description": (
            "Work across TypeScript/React frontends and Go/SQL backend services to make "
            "identity and network ACL management simple."
        ),
        "required_skills": ["TypeScript", "React", "Go", "SQL", "Security"],
        "preferred_skills": ["OAuth", "Tailwind CSS", "PostgreSQL", "Linux"],
        "external_apply_url": "https://tailscale.com/careers",
        "source_url": "https://tailscale.com/careers",
        "verification_status": "demo",
        "verified_at": None,
        "verification_notes": _DEMO_NOTE,
    },
]
