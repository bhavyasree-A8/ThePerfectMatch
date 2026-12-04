# ThePerfectMatch 🎯

### Find the job that's the perfect match for you.

**ThePerfectMatch** is an AI-powered personalized job discovery and application preparation platform designed to help candidates find relevant opportunities based on their skills, experience, and career goals.

Instead of endlessly scrolling through job listings, candidates can build their profiles, upload resumes, discover relevant opportunities, and understand how well each job matches their qualifications.

\<p align="center">   \<a href="[https://theperfectmatch.pages.dev](https://theperfectmatch.pages.dev)">\<strong>🌐 Live Demo\</strong>\</a>   \&nbsp; • \&nbsp;   \<a href="[https://github.com/bhavyasree-A8/ThePerfectMatch](https://github.com/bhavyasree-A8/ThePerfectMatch)">\<strong>💻 GitHub Repository\</strong>\</a>   \&nbsp; • \&nbsp;   \<a href="[https://theperfectmatch-api.onrender.com](https://theperfectmatch-api.onrender.com)">\<strong>⚙️ Backend API\</strong>\</a> \</p>

---

## ✨ Features

- **Resume Upload & Parsing:** Upload PDF and DOCX resumes to extract candidate information.
- **Candidate Profile Intelligence:** Build a structured candidate profile from resume information.
- **Personalized Job Discovery:** Explore job opportunities based on candidate profiles.
- **Job Matching:** View match scores to understand how well opportunities align with your profile.
- **Job Filtering:** Find opportunities using relevant filters.
- **Save Jobs:** Bookmark opportunities for later.
- **Job Details:** Explore job descriptions and follow external application links.
- **Secure Authentication:** Supabase-powered authentication.
- **Private Resume Storage:** Secure resume storage through Supabase Storage.

## 🛠️ Tech Stack

| Layer            | Technologies                                  |
| ---------------- | --------------------------------------------- |
| Frontend         | Next.js, React, TypeScript, Tailwind CSS      |
| Backend          | Python, FastAPI                               |
| Database         | PostgreSQL, Supabase                          |
| ORM & Migrations | SQLAlchemy, Alembic                           |
| Authentication   | Supabase Auth                                 |
| File Storage     | Supabase Storage                              |
| Frontend Hosting | Cloudflare Pages                              |
| Backend Hosting  | Render                                        |
| AI Integration   | AI provider abstraction (currently mock mode) |

## 🏗️ Architecture

```text
                 Candidate
                     |
                     v
          Next.js Frontend
          (Cloudflare Pages)
                     |
                     v
             FastAPI Backend
                 (Render)
                     |
          +----------+----------+
          |          |          |
          v          v          v
      Supabase   Supabase    AI Provider
      PostgreSQL   Storage    (Mock mode)
          |
          v
   Candidate Profiles
      Jobs & Saved Jobs
```

## 🚀 Getting Started

### Prerequisites

- Node.js
- Python 3.13+
- Git
- Supabase project

### 1. Clone the repository

```bash
git clone https://github.com/bhavyasree-A8/ThePerfectMatch.git

cd ThePerfectMatch
```

### 2. Frontend setup

```bash
cd frontend

npm install
```

Create a `.env.local` file inside the `frontend` directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_publishable_key
```

Start the development server:

```bash
npm run dev
```

Frontend: `http://localhost:3000`

### 3. Backend setup

Open another terminal:

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the backend environment variables using the project's `.env.example` as a reference.

Run database migrations:

```bash
alembic upgrade head
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Backend: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

---

## 🌐 Deployment

| Component                 | Platform         | URL                                                                                            |
| ------------------------- | ---------------- | ---------------------------------------------------------------------------------------------- |
| Frontend                  | Cloudflare Pages | [https://theperfectmatch.pages.dev](https://theperfectmatch.pages.dev)                         |
| Backend API               | Render           | [https://theperfectmatch-api.onrender.com](https://theperfectmatch-api.onrender.com)           |
| API Documentation         | FastAPI          | [https://theperfectmatch-api.onrender.com/docs](https://theperfectmatch-api.onrender.com/docs) |
| Database & Authentication | Supabase         | Private project                                                                                |

## 🧪 Current Project Status

The project currently includes the core candidate profile, resume processing, job discovery, matching, saved jobs, and job details workflows.

- Frontend deployed on Cloudflare Pages.
- Backend deployed on Render.
- Supabase PostgreSQL configured.
- Supabase authentication and private storage integrated.
- AI provider currently operates in mock mode.
- The current curated job dataset contains demo opportunities, not verified live vacancies.

**Note:** This is an actively developed project. Features and integrations are being improved continuously.

## 🔒 Security

- Environment variables are used for sensitive configuration.
- Supabase service-role credentials remain backend-only.
- Resume storage is configured as a private bucket.
- Application data access is enforced through backend authorization.

Never commit `.env` files, database passwords, or secret API keys.

## 🗺️ Roadmap

- [ ] Integrate a production AI provider for intelligent resume analysis.
- [ ] Improve semantic job matching.
- [ ] Integrate live job data sources.
- [ ] Add personalized application preparation.
- [ ] Introduce job-specific interview preparation.
- [ ] Improve candidate profile intelligence.
- [ ] Expand automated testing and monitoring.

## 👩‍💻 Author

**Bhavya Sree**

B.Tech — Electronics and Communication Engineering

Interested in Software Engineering, Artificial Intelligence, and building products that solve real-world problems.

---

\<p align="center">
&#x20; \<strong>ThePerfectMatch\</strong>\<br/>
&#x20; Find opportunities that match your potential. 🚀
\</p>
