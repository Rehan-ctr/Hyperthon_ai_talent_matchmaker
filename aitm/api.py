from __future__ import annotations

from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from sqlmodel import Session, select

from .db import (
	DeveloperORM,
	DeveloperSkillORM,
	PastProjectORM,
	ProjectORM,
	get_engine,
	init_db,
)
from .models import Developer, Project
from .matching import rank_developers


app = FastAPI(title="AI Talent Matchmaker")
engine = get_engine()
init_db(engine)


@app.get("/", response_class=HTMLResponse)
def root():
    html = (
        """
        <!DOCTYPE html>
        <html>
          <head><meta charset=\"utf-8\"><title>AI Talent Matchmaker</title></head>
          <body style=\"font-family: system-ui, Arial; margin: 2rem;\">
            <h1>AI Talent Matchmaker</h1>
            <p>Server is running.</p>
            <ul>
              <li><a href=\"/docs\">Open API Docs</a></li>
              <li><a href=\"/app\">Open Minimal App</a></li>
            </ul>
          </body>
        </html>
        """
    )
    return HTMLResponse(content=html)


@app.get("/app", response_class=HTMLResponse)
def app_page():
    html = (
        """
        <!DOCTYPE html>
        <html>
          <head><meta charset=\"utf-8\"><title>Minimal App</title></head>
          <body style=\"font-family: system-ui, Arial; margin: 2rem;\">
            <h2>Minimal App</h2>
            <p>This is a minimal UI. Use <a href=\"/docs\">/docs</a> to call APIs.</p>
          </body>
        </html>
        """
    )
    return HTMLResponse(content=html)


def _serialize_developer(orm: DeveloperORM) -> Developer:
	return Developer(
		developerID=orm.developer_id,
		skills=[s.skill for s in orm.skills],
		expertiseLevel=orm.expertise_level,
		experienceYears=orm.experience_years,
		projectHistory=[
			{
				"project_name": p.project_name,
				"domain_tags": [t.strip() for t in (p.domain_tags or "").split(",") if t.strip()],
				"rating": p.rating,
				"success_metric": p.success_metric,
			}
			for p in orm.projects
		],
		hourlyRate=orm.hourly_rate,
		availability=orm.availability,
		avg_rating=orm.avg_rating,
	)


def _serialize_project(orm: ProjectORM) -> Project:
	return Project(
		projectID=orm.project_id,
		requiredSkills=[s.strip() for s in (orm.required_skills or "").split(",") if s.strip()],
		complexity=orm.complexity,
		budgetRange=orm.budget_range,
		durationEstimate=orm.duration_estimate,
		requiredExpertiseLevel=orm.required_expertise_level,
		deliverables=[d.strip() for d in (orm.deliverables or "").split(",") if d.strip()],
	)


@app.post("/developers", response_model=Developer)
def create_developer(dev: Developer):
	with Session(engine) as session:
		# upsert by developer_id
		existing = session.exec(select(DeveloperORM).where(DeveloperORM.developer_id == dev.developer_id)).first()
		if existing:
			raise HTTPException(status_code=409, detail="Developer already exists")
		orm = DeveloperORM(
			developer_id=dev.developer_id,
			expertise_level=dev.expertise_level,
			experience_years=dev.experience_years,
			hourly_rate=dev.hourly_rate,
			availability=dev.availability,
			avg_rating=dev.avg_rating,
		)
		session.add(orm)
		session.commit()
		session.refresh(orm)
		# skills
		for s in dev.skills:
			session.add(DeveloperSkillORM(developer_id=orm.id, skill=s))
		# projects
		for p in dev.project_history:
			session.add(
				PastProjectORM(
					developer_id=orm.id,
					project_name=p.project_name,
					domain_tags=", ".join(p.domain_tags or []),
					rating=p.rating,
					success_metric=p.success_metric,
				)
			)
		session.commit()
		session.refresh(orm)
		return _serialize_developer(orm)


@app.get("/developers", response_model=List[Developer])
def list_developers():
	with Session(engine) as session:
		rows = session.exec(select(DeveloperORM)).all()
		return [_serialize_developer(r) for r in rows]


@app.post("/projects", response_model=Project)
def create_project(p: Project):
	with Session(engine) as session:
		existing = session.exec(select(ProjectORM).where(ProjectORM.project_id == p.project_id)).first()
		if existing:
			raise HTTPException(status_code=409, detail="Project already exists")
		orm = ProjectORM(
			project_id=p.project_id,
			required_skills=", ".join(p.required_skills or []),
			complexity=p.complexity,
			budget_range=p.budget_range,
			duration_estimate=p.duration_estimate,
			required_expertise_level=p.required_expertise_level,
			deliverables=", ".join(p.deliverables or []),
		)
		session.add(orm)
		session.commit()
		session.refresh(orm)
		return _serialize_project(orm)


@app.get("/projects", response_model=List[Project])
def list_projects():
	with Session(engine) as session:
		rows = session.exec(select(ProjectORM)).all()
		return [_serialize_project(r) for r in rows]


@app.get("/match/{project_id}")
def match_project(project_id: str, top_n: int = 5):
	with Session(engine) as session:
		proj = session.exec(select(ProjectORM).where(ProjectORM.project_id == project_id)).first()
		if not proj:
			raise HTTPException(status_code=404, detail="Project not found")
		devs = session.exec(select(DeveloperORM)).all()
		developers = [_serialize_developer(d) for d in devs]
		project = _serialize_project(proj)
		results = rank_developers(developers, project, top_n=top_n)
		return [
			{
				"developerID": r.developer.developer_id,
				"score": r.score.total,
				"breakdown": {
					"skill": r.score.skill_match,
					"experience": r.score.experience,
					"expertise": r.score.expertise_alignment,
					"preference": r.score.preference,
				},
			}
			for r in results
		]


