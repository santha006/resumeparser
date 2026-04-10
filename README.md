# 📄 Resume Parser & Data Normalization Engine

An intelligent **Django-based web application** that converts unstructured resume text into clean, structured JSON — ready for database storage, table display, and CSV/JSON export.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Django](https://img.shields.io/badge/Django-6.0-green)
![SQLite](https://img.shields.io/badge/Database-SQLite-orange)

## ✨ Features

- **Intelligent Parsing** — Handles comma-separated, paragraph text, OCR output, and messy input
- **Spelling Correction** — Fixes common misspellings (`pythohn` → Python, `javascrpt` → JavaScript)
- **200+ Skill Recognition** — Normalizes and deduplicates technical skills
- **Education Normalization** — Expands abbreviations (`btech` → BTech) with field detection
- **Location Merging** — Combines city + state (`chennai, tamil nadu` → Chennai, Tamil Nadu)
- **Experience Detection** — Extracts years and classifies as Fresher/Junior/Mid/Senior
- **Premium Dark UI** — Glassmorphism design with animations and syntax-highlighted JSON output
- **Data Table** — Sortable, searchable table with skill tags and level badges
- **Export** — Download all data as CSV or JSON

## 🚀 Quick Start

```bash
# Install dependencies
pip install django

# Run migrations
python manage.py migrate

# Start the server
python manage.py runserver
```

Then open **http://localhost:8000/** in your browser.

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Main UI page |
| `POST` | `/api/parse/` | Parse resume text → JSON |
| `GET` | `/api/resumes/` | List all parsed resumes |
| `GET` | `/api/export/csv/` | Export as CSV |
| `GET` | `/api/export/json/` | Export as JSON |
| `DELETE` | `/api/resumes/<id>/delete/` | Delete single resume |
| `DELETE` | `/api/resumes/clear/` | Delete all resumes |

## 🧪 Example

**Input:**
```
ram,btech informatio technology,chennai,tamil nadu, i know css,html,pythohn,java
```

**Output:**
```json
{
  "name": "Ram",
  "education": "BTech Information Technology",
  "location": "Chennai, Tamil Nadu",
  "skills": ["CSS", "HTML", "Java", "Python"],
  "experience": {
    "years": "0",
    "experience_level": "Fresher"
  }
}
```

## 🏗️ Project Structure

```
├── manage.py
├── resume_project/        # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── parser/                # Main app
    ├── models.py          # ParsedResume model
    ├── views.py           # API views
    ├── urls.py            # URL routing
    ├── parser_service.py  # Intelligent parsing engine
    ├── templates/parser/
    │   └── index.html     # Premium SPA template
    └── static/parser/
        └── styles.css     # Dark theme design system
```

## 📝 License

MIT License
