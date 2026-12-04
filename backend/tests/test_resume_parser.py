from app.services.parsers import parse_resume_text


def test_parse_well_formatted_resume_extracts_all_major_sections() -> None:
    resume_text = """
Jane Doe
jane.doe@example.com | +1 (415) 555-0192 | https://github.com/janedoe

Summary
Backend engineer with 4 years of experience building scalable APIs in Python and FastAPI.

Skills
Languages: Python, TypeScript, SQL
Frameworks & Libraries: FastAPI, SQLAlchemy, React, Next.js
Tools & Platforms: PostgreSQL, Docker, Git, CI/CD

Experience
Senior Backend Engineer | Acme Corp | Jan 2022 - Present
- Designed REST APIs using FastAPI and PostgreSQL serving 50k daily requests.
- Reduced query latency by 35% through indexing and query profiling.

Software Engineer | Beta Systems | Jun 2020 - Dec 2021
- Built internal ETL pipelines in Python.

Education
B.Tech in Computer Science | National Institute of Technology | 2016 - 2020 | CGPA: 8.9/10

Projects
ThePerfectMatch | Python, FastAPI, Next.js
- Built an explainable candidate-job matching assistant.

Achievements
- AWS Certified Developer - Associate
- Winner, Internal Engineering Hackathon 2023
""".strip()

    result = parse_resume_text(resume_text)

    assert result.extraction_status == "success"
    assert result.warnings == []
    assert result.raw_text == resume_text

    profile = result.profile
    assert profile.full_name == "Jane Doe"
    assert profile.email == "jane.doe@example.com"
    assert profile.phone == "+1 (415) 555-0192"
    assert profile.summary == (
        "Backend engineer with 4 years of experience building scalable APIs in Python and FastAPI."
    )
    assert profile.skills == [
        "Python",
        "TypeScript",
        "SQL",
        "FastAPI",
        "SQLAlchemy",
        "React",
        "Next.js",
        "PostgreSQL",
        "Docker",
        "Git",
        "CI/CD",
    ]
    assert len(profile.experience) == 2
    assert profile.experience[0].role == "Senior Backend Engineer"
    assert profile.experience[0].organization == "Acme Corp"
    assert profile.experience[0].dates == "Jan 2022 - Present"
    assert "50k daily requests" in (profile.experience[0].description or "")

    assert len(profile.education) == 1
    assert profile.education[0].degree == "B.Tech in Computer Science"
    assert profile.education[0].institution == "National Institute of Technology"
    assert profile.education[0].dates == "2016 - 2020"
    assert profile.education[0].grade == "CGPA: 8.9/10"

    assert len(profile.projects) == 1
    assert profile.projects[0].name == "ThePerfectMatch"
    assert profile.projects[0].technologies == ["Python", "FastAPI", "Next.js"]
    assert "explainable candidate-job matching assistant" in (
        profile.projects[0].description or ""
    )

    assert profile.achievements == [
        "AWS Certified Developer - Associate",
        "Winner, Internal Engineering Hackathon 2023",
    ]


def test_parse_resume_with_missing_sections_does_not_invent_data() -> None:
    resume_text = """
Aarav Sharma
aarav@example.org

Skills: Python, SQLite
""".strip()

    result = parse_resume_text(resume_text)

    assert result.extraction_status == "partial"
    assert result.profile.full_name == "Aarav Sharma"
    assert result.profile.email == "aarav@example.org"
    assert result.profile.phone is None
    assert result.profile.summary is None
    assert result.profile.skills == ["Python", "SQLite"]
    assert result.profile.education == []
    assert result.profile.experience == []
    assert result.profile.projects == []
    assert result.profile.achievements == []
    assert any("phone" in w.lower() for w in result.warnings)
    assert any("education" in w.lower() for w in result.warnings)
    assert any("experience" in w.lower() for w in result.warnings)


def test_parse_different_section_heading_variations() -> None:
    resume_text = """
Priya Nair
priya.nair@domain.in
+91 98765 43210

ABOUT ME
Focused data analyst transitioning into backend engineering.

TECH STACK
Python • Pandas • FastAPI

WORK HISTORY
Data Analyst at Insights Lab (2021 - 2024)
* Automated weekly KPI reporting dashboards.

ACADEMIC BACKGROUND
Master of Science in Data Science, Metro University, 2019 - 2021, 88.5%

PERSONAL PROJECTS
1. Resume Analyzer (Python, pypdf)
* Extracts clean text from PDF documents.

CERTIFICATIONS & AWARDS
* Google Data Analytics Certificate
""".strip()

    result = parse_resume_text(resume_text)

    assert result.extraction_status == "success"
    assert result.profile.full_name == "Priya Nair"
    assert result.profile.summary == "Focused data analyst transitioning into backend engineering."
    assert result.profile.skills == ["Python", "Pandas", "FastAPI"]
    assert len(result.profile.experience) == 1
    assert result.profile.experience[0].role == "Data Analyst"
    assert result.profile.experience[0].organization == "Insights Lab"
    assert result.profile.experience[0].dates == "2021 - 2024"
    assert len(result.profile.education) == 1
    assert result.profile.education[0].degree == "Master of Science in Data Science"
    assert result.profile.education[0].institution == "Metro University"
    assert result.profile.education[0].dates == "2019 - 2021"
    assert result.profile.education[0].grade == "88.5%"
    assert len(result.profile.projects) == 1
    assert result.profile.projects[0].name == "Resume Analyzer"
    assert result.profile.projects[0].technologies == ["Python", "pypdf"]
    assert result.profile.achievements == ["Google Data Analytics Certificate"]


def test_parse_messy_formatting_preserves_raw_text_and_extracts_cleanly() -> None:
    resume_text = """
===   CURRICULUM VITAE   ===
   Rahul   Verma   |   rahul.v@mail.com   |   9876543210

--- CORE COMPETENCIES ---
   Python ,  Python ,  FastAPI  /  Docker  ;  PostgreSQL

--- EMPLOYMENT ---
Backend Developer - CloudNine Labs - Mar 2022 to Current
Built internal microservices.
Tech Stack: Python, Docker
""".strip()

    result = parse_resume_text(resume_text)

    assert result.raw_text == resume_text
    assert result.profile.full_name == "Rahul Verma"
    assert result.profile.email == "rahul.v@mail.com"
    assert result.profile.phone == "9876543210"
    assert result.profile.skills == ["Python", "FastAPI", "Docker", "PostgreSQL"]
    assert len(result.profile.experience) == 1
    assert result.profile.experience[0].role == "Backend Developer"
    assert result.profile.experience[0].organization == "CloudNine Labs"
    assert result.profile.experience[0].dates == "Mar 2022 to Current"
    assert "Built internal microservices." in (result.profile.experience[0].description or "")


def test_parse_ambiguous_personal_details_stays_conservative() -> None:
    resume_text = """
Senior Backend Engineer
Alex Morgan
Jordan Lee
first@example.com
second@example.com

Skills: Python, FastAPI
""".strip()

    result = parse_resume_text(resume_text)

    assert result.extraction_status == "partial"
    assert result.profile.full_name is None
    assert result.profile.email == "first@example.com"
    assert result.profile.phone is None
    assert any("full_name" in w or "name" in w.lower() for w in result.warnings)
    assert any("multiple email" in w.lower() for w in result.warnings)


def test_parse_empty_or_nearly_empty_resume_text_returns_failed_without_invention() -> None:
    for sample in ("", "   \n\t  ", "Short text"):
        result = parse_resume_text(sample)
        assert result.extraction_status == "failed"
        assert result.raw_text == sample
        assert result.profile.full_name is None
        assert result.profile.email is None
        assert result.profile.phone is None
        assert result.profile.summary is None
        assert result.profile.skills == []
        assert result.profile.education == []
        assert result.profile.experience == []
        assert result.profile.projects == []
        assert result.profile.achievements == []
        assert len(result.warnings) >= 1


def test_parse_does_not_mistake_date_ranges_for_phone_numbers() -> None:
    resume_text = """
Software Engineer Profile
Experience
Backend Intern | StartupXYZ | 2021 - 2023
- Worked on API tests.
""".strip()

    result = parse_resume_text(resume_text)

    assert result.profile.full_name is None
    assert result.profile.phone is None
    assert result.profile.email is None
    assert len(result.profile.experience) == 1
    assert result.profile.experience[0].dates == "2021 - 2023"


def test_parse_experience_retains_short_unbulleted_descriptions_across_entries() -> None:
    resume_text = """
Maya Lin
maya@example.com

Experience
Backend Engineer | Northstar Tech | 2022 - Present
Led API migration.
- Tech Stack: Python, FastAPI

Junior Developer
Southwind Labs | 2020 - 2022
Maintained SQL pipelines.
""".strip()

    result = parse_resume_text(resume_text)

    assert len(result.profile.experience) == 2

    first, second = result.profile.experience
    assert first.role == "Backend Engineer"
    assert first.organization == "Northstar Tech"
    assert first.dates == "2022 - Present"
    assert first.description == "Led API migration."

    assert second.role == "Junior Developer"
    assert second.organization == "Southwind Labs"
    assert second.dates == "2020 - 2022"
    assert second.description == "Maintained SQL pipelines."


def test_parse_academic_resume_education_projects_skills_and_patents_regression() -> None:
    resume_text = "\n".join(
        [
            "PONNAMANDA BHAVYA SREE",
            "bhavyasreeraju@gmail.com",
            "",
            "+91 9398900783",
            "",
            "Portfolio",
            "",
            "LinkedIn",
            "",
            "GitHub",
            "",
            "Professional Summary",
            (
                "Final-year Electronics and Communication Engineering student with a minor in "
                "Data Science, possessing knowledge"
            ),
            "of electronics, programming, MATLAB, and machine learning.",
            "Education",
            "B.Tech – Electronics and Communication Engineering, Minor: Data Science,",
            "BVRIT Hyderabad College of Engineering for Women",
            "CGPA: 8.10/10",
            "2023 – 2027",
            "Intermediate, Sri Chaitanya Junior College",
            "Percentage: 92.1%",
            "2021 – 2023",
            "Secondary School Education",
            "Percentage: 100%",
            "Technical Skills",
            "Programming Languages",
            "Java, Python",
            "Tools & Technologies",
            "MATLAB, Git, GitHub",
            "Database",
            "SQL",
            "Electronics",
            "Digital Electronics, Analog Electronics, Basic Electrical",
            "Circuits, Sensors and Transducers, Computer",
            "Organization and architecture, Linux",
            "Technical Areas",
            "Embedded Systems Fundamentals, Microcontrollers,",
            "Machine Learning, Data Analysis, Artificital Intelligence",
            "Academic Projects",
            "Air Mouse – Gesture-Controlled Mouse",
            (
                "•Developed a gesture-controlled mouse system using electronic hardware and "
                "sensor-based input."
            ),
            (
                "•Implemented hand movement-based cursor control to enable touch-free "
                "computer interaction."
            ),
            "•Applied concepts of electronics, sensor interfacing, and human-computer interaction.",
            "RFID-Based MP3 Player",
            (
                "•Developing an RFID-based audio playback system that uses RFID cards to "
                "trigger specific audio tracks."
            ),
            (
                "•Exploring RFID interfacing and hardware integration for contactless audio "
                "selection."
            ),
            "•Applying concepts of embedded systems and electronic device interfacing.",
            "Brain Tumor Detection Using Deep Learning",
            "•Developed a brain tumor classification model using ResNet50 transfer learning.",
            (
                "•Performed MRI image preprocessing and binary classification of tumor and "
                "non-tumor images."
            ),
            "•Achieved approximately 89% classification accuracy using MATLAB.",
            "Air Quality Monitoring System",
            (
                "•Developed an electronic system to monitor air quality using "
                "sensor-based measurements."
            ),
            "•Worked on integrating electronic components for environmental parameter monitoring.",
            (
                "•Explored real-time monitoring and applications of electronics in "
                "environmental safety."
            ),
            "Smart Truck Loading Optimization System",
            (
                "•Developed a web-based application to optimize truck loading operations and "
                "improve space utilization."
            ),
            (
                "•Built the application using React.js for the frontend and Node.js with "
                "Express.js for backend development."
            ),
            (
                "•Implemented functionality to manage truck loading information and support "
                "efficient allocation of cargo."
            ),
            "Patents & Certifications",
            (
                "Air Mouse Based Gesture-Controlled Human Computer Interaction System | "
                "Patent Published"
            ),
            (
                "Inventor of a patent focused on gesture-based wireless cursor control using "
                "ESP32 and motion sensing technologies."
            ),
            (
                "Method and Assay for Determining the Presence of Nucleic Acid in Sample | "
                "Patent Published"
            ),
            (
                "Contributed to the development of a method for detecting target nucleic acids "
                "in biological samples to improve"
            ),
            "biological sample analysis and molecular diagnostics.",
            "MATLAB Certification – MatLab",
        ]
    )

    result = parse_resume_text(resume_text)
    profile = result.profile

    assert profile.full_name == "PONNAMANDA BHAVYA SREE"
    assert profile.email == "bhavyasreeraju@gmail.com"
    assert profile.phone == "+91 9398900783"
    assert not any("multiple phone" in w.lower() for w in result.warnings)
    assert profile.experience == []

    # Three accurate education entries without swapping or fabrication
    assert len(profile.education) == 3
    btech, inter, ssc = profile.education
    assert btech.degree == "B.Tech – Electronics and Communication Engineering, Minor: Data Science"
    assert btech.institution == "BVRIT Hyderabad College of Engineering for Women"
    assert btech.dates == "2023 – 2027"
    assert btech.grade == "CGPA: 8.10/10"

    assert inter.degree == "Intermediate"
    assert inter.institution == "Sri Chaitanya Junior College"
    assert inter.dates == "2021 – 2023"
    assert inter.grade == "Percentage: 92.1%"

    assert ssc.degree == "Secondary School Education"
    assert ssc.institution is None
    assert ssc.dates is None
    assert ssc.grade == "Percentage: 100%"

    # Skill subheadings excluded; wrapped multiword skills preserved intact
    for subheading in (
        "Programming Languages",
        "Tools & Technologies",
        "Database",
        "Electronics",
        "Technical Areas",
    ):
        assert subheading not in profile.skills
    assert "Java" in profile.skills
    assert "Python" in profile.skills
    assert "MATLAB" in profile.skills
    assert "Python MATLAB" not in profile.skills
    assert "Basic Electrical Circuits" in profile.skills
    assert "Computer Organization and architecture" in profile.skills
    assert "Embedded Systems Fundamentals" in profile.skills
    assert "Machine Learning" in profile.skills
    assert "Data Analysis" in profile.skills
    assert "Basic Electrical" not in profile.skills
    assert "Computer" not in profile.skills

    # Five distinct academic projects with no cross-project or patent merging
    assert len(profile.projects) == 5
    project_names = [proj.name for proj in profile.projects]
    assert project_names == [
        "Air Mouse – Gesture-Controlled Mouse",
        "RFID-Based MP3 Player",
        "Brain Tumor Detection Using Deep Learning",
        "Air Quality Monitoring System",
        "Smart Truck Loading Optimization System",
    ]
    assert "RFID-Based MP3 Player" not in (profile.projects[0].description or "")
    assert "Patents & Certifications" not in (profile.projects[4].description or "")
    assert "ResNet50" in (profile.projects[2].description or "")
    assert "React.js" in (profile.projects[4].description or "")

    # Two patents + one MATLAB certification stored in achievements
    assert len(profile.achievements) == 3
    assert any("Air Mouse Based Gesture-Controlled" in item for item in profile.achievements)
    assert any("Nucleic Acid in Sample" in item for item in profile.achievements)
    assert any("MATLAB Certification" in item for item in profile.achievements)


def test_parse_header_role_tagline_does_not_suppress_candidate_name() -> None:
    resume_text = "\n".join(
        [
            "PONNAMANDA BHAVYA SREE",
            "Software Developer | AI Enthusiast",
            "bhavyasreeraju@gmail.com",
            "09398900783",
            "Skills: Java, Node.js, SQL",
        ]
    )
    result = parse_resume_text(resume_text)
    assert result.profile.full_name == "PONNAMANDA BHAVYA SREE"
    assert result.profile.phone == "09398900783"
    assert not any("multiple candidate name" in w.lower() for w in result.warnings)
