from __future__ import annotations

from typing import Optional

import os
from sqlmodel import SQLModel, Field, Session, create_engine, select, Relationship


class DeveloperORM(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	developer_id: str = Field(index=True, unique=True)
	expertise_level: str
	experience_years: float
	hourly_rate: float
	availability: str
	avg_rating: Optional[float] = None

	projects: list[PastProjectORM] = Relationship(back_populates="developer")
	skills: list[DeveloperSkillORM] = Relationship(back_populates="developer")


class PastProjectORM(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	developer_id: int = Field(foreign_key="developerorm.id")
	project_name: str
	domain_tags: str  # comma separated
	rating: Optional[float] = None
	success_metric: Optional[float] = None

	developer: DeveloperORM = Relationship(back_populates="projects")


class DeveloperSkillORM(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	developer_id: int = Field(foreign_key="developerorm.id")
	skill: str

	developer: DeveloperORM = Relationship(back_populates="skills")


class ProjectORM(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	project_id: str = Field(index=True, unique=True)
	required_skills: str  # comma separated
	complexity: str
	budget_range: str
	duration_estimate: str
	required_expertise_level: str
	deliverables: str  # comma separated


def get_engine(db_url: str | None = None):
    # Use env var if provided; on Vercel, writable path is /tmp
    if not db_url:
        db_url = os.getenv("AITM_DB_URL") or "sqlite:////tmp/aitm.db" if os.getenv("VERCEL") else "sqlite:///./aitm.db"
    engine = create_engine(db_url, echo=False)
	return engine


def init_db(engine):
	SQLModel.metadata.create_all(engine)


