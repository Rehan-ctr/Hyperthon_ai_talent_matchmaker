AI Talent Matchmaker
====================

Intelligent matching system for AI-focused freelance projects. It ranks developers by skill alignment, experience, expertise fit, and preferences like rate and availability.

Project layout
--------------

- `aitm/`: Python package with models, skill utilities, and matching logic
- `demo.py`: Runnable script that prints top 5 developer matches for a sample project
- `requirements.txt`: Python dependencies

Quickstart
----------

1) Create and activate a virtual environment

```bash
python -m venv .venv
./.venv/Scripts/activate  # PowerShell on Windows: .venv\\Scripts\\Activate.ps1
```

2) Install dependencies

```bash
pip install -r requirements.txt
```

3) Run the demo

```bash
python demo.py
```

How it works
------------

- Skill normalization uses a canonical taxonomy with synonym mapping.
- Matching combines:
  - Skill match (exact and related skills)
  - Experience factor (years and past-project relevance)
  - Expertise alignment (meets/exceeds minimum level)
  - Preferences (hourly rate vs. inferred project budget, availability, historical ratings)

Configuration
-------------

Weights can be tuned in `aitm/matching.py` via `DEFAULT_WEIGHTS`.


