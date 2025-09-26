from __future__ import annotations

from typing import List, Optional, Literal, Dict
from pydantic import BaseModel, Field, validator


ExpertiseLevel = Literal["Junior", "Mid-Level", "Senior", "Expert"]
Availability = Literal["Full-time", "Part-time", "Project-based"]


class PastProject(BaseModel):
	project_name: str
	domain_tags: List[str] = Field(default_factory=list)
	rating: Optional[float] = Field(default=None, ge=0.0, le=5.0)
	success_metric: Optional[float] = Field(
		default=None,
		description="Normalized 0-1 metric expressing outcome (e.g., KPI achievement)",
		ge=0.0,
		le=1.0,
	)


class Developer(BaseModel):
	developer_id: str = Field(alias="developerID")
	skills: List[str] = Field(default_factory=list)
	expertise_level: ExpertiseLevel = Field(alias="expertiseLevel")
	experience_years: float = Field(alias="experienceYears", ge=0.0)
	project_history: List[PastProject] = Field(alias="projectHistory", default_factory=list)
	hourly_rate: float = Field(alias="hourlyRate", ge=0.0)
	availability: Availability
	avg_rating: Optional[float] = Field(default=None, ge=0.0, le=5.0)

	@validator("skills", pre=True)
	def _lowercase_skills(cls, v: List[str]) -> List[str]:
		return [s.strip() for s in v] if v else []


class Project(BaseModel):
	project_id: str = Field(alias="projectID")
	required_skills: List[str] = Field(alias="requiredSkills", default_factory=list)
	complexity: Literal["Low", "Medium", "High"]
	budget_range: str = Field(alias="budgetRange")
	duration_estimate: str = Field(alias="durationEstimate")
	deliverables: List[str] = Field(default_factory=list)
	required_expertise_level: ExpertiseLevel = Field(alias="requiredExpertiseLevel")

	@validator("required_skills", pre=True)
	def _lowercase_required_skills(cls, v: List[str]) -> List[str]:
		return [s.strip() for s in v] if v else []


class MatchScoreBreakdown(BaseModel):
	skill_match: float
	experience: float
	expertise_alignment: float
	preference: float
	total: float
	components: Dict[str, float] = Field(default_factory=dict)


class RankedDeveloper(BaseModel):
	developer: Developer
	score: MatchScoreBreakdown

