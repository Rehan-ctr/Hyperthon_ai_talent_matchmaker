from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

import numpy as np

from .models import Developer, Project, MatchScoreBreakdown, RankedDeveloper
from .skills import canonicalize_skills, jaccard_similarity, expertise_meets_requirement


DEFAULT_WEIGHTS: Dict[str, float] = {
	"skill_match": 0.5,
	"experience": 0.2,
	"expertise_alignment": 0.2,
	"preference": 0.1,
}


def _clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
	return max(minimum, min(maximum, value))


def _parse_budget_midpoint(budget_range: str) -> float:
	# expects formats like "$5k - $10k" or "$3,000 - $6,500"; returns midpoint hourly equivalent heuristic
	range_str = budget_range.lower().replace("$", "").replace(",", "").replace("k", "000")
	parts = [p.strip() for p in range_str.split("-")]
	try:
		low = float(parts[0]) if parts and parts[0] else 0.0
		high = float(parts[1]) if len(parts) > 1 else low
		mid = (low + high) / 2.0
		# Heuristic: convert project budget midpoint to implied hourly using 160h per month and 1 month min
		return max(1.0, mid / 160.0)
	except Exception:
		return 50.0


def compute_skill_match(required_skills: Iterable[str], developer_skills: Iterable[str]) -> float:
	# Jaccard on canonicalized sets
	return jaccard_similarity(required_skills, developer_skills)


def compute_experience_factor(experience_years: float, relevance: float) -> float:
	# Map years to [0,1] with diminishing returns; relevance in [0,1]
	years_component = 1.0 - np.exp(-experience_years / 5.0)
	return _clamp(0.7 * years_component + 0.3 * relevance)


def compute_expertise_alignment(dev_level: str, required_level: str) -> float:
	meets, delta = expertise_meets_requirement(dev_level, required_level)
	if not meets:
		return 0.0
	# Reward higher seniority modestly beyond requirement
	return _clamp(0.7 + 0.1 * min(3, max(0, delta)))


def compute_preference_alignment(
	developer: Developer,
	project: Project,
	availability_preference: Dict[str, float] | None = None,
) -> Tuple[float, Dict[str, float]]:
	availability_preference = availability_preference or {
		"Full-time": 1.0,
		"Part-time": 0.8,
		"Project-based": 0.9,
	}
	components: Dict[str, float] = {}

	# Rate alignment
	budget_hourly = _parse_budget_midpoint(project.budget_range)
	rate_ratio = budget_hourly / max(1.0, developer.hourly_rate)
	rate_score = _clamp(rate_ratio)
	components["rate_alignment"] = rate_score

	# Availability
	availability_score = availability_preference.get(developer.availability, 0.7)
	components["availability"] = availability_score

	# Historical rating (optional)
	rating_score = 0.0
	if developer.avg_rating is not None:
		rating_score = _clamp(developer.avg_rating / 5.0)
	components["rating"] = rating_score

	# Aggregate preference
	preference_score = _clamp(0.5 * rate_score + 0.3 * availability_score + 0.2 * rating_score)
	return preference_score, components


def score_developer(
	developer: Developer,
	project: Project,
	weights: Dict[str, float] | None = None,
) -> MatchScoreBreakdown:
	weights = weights or DEFAULT_WEIGHTS

	skill_score = compute_skill_match(project.required_skills, developer.skills)

	# Relevance from past projects: fraction of past projects sharing any required skill
	if developer.project_history:
		relevant = 0
		for p in developer.project_history:
			if any(rs.lower() in [d.lower() for d in p.domain_tags] for rs in project.required_skills):
				relevant += 1
		relevance = relevant / max(1, len(developer.project_history))
	else:
		relevance = 0.0

	exp_score = compute_experience_factor(developer.experience_years, relevance)

	exp_align = compute_expertise_alignment(developer.expertise_level, project.required_expertise_level)

	pref_score, pref_components = compute_preference_alignment(developer, project)

	total = (
		weights["skill_match"] * skill_score
		+ weights["experience"] * exp_score
		+ weights["expertise_alignment"] * exp_align
		+ weights["preference"] * pref_score
	)

	return MatchScoreBreakdown(
		skill_match=skill_score,
		experience=exp_score,
		expertise_alignment=exp_align,
		preference=pref_score,
		total=_clamp(total),
		components={"preference": pref_components["rate_alignment"]},
	)


def rank_developers(
	developers: List[Developer],
	project: Project,
	weights: Dict[str, float] | None = None,
	top_n: int = 5,
) -> List[RankedDeveloper]:
	scored: List[RankedDeveloper] = []
	for d in developers:
		breakdown = score_developer(d, project, weights)
		scored.append(RankedDeveloper(developer=d, score=breakdown))
	# Sort by total desc, then skill match desc, then hourly ascending as tiebreaker
	scored.sort(key=lambda r: (-r.score.total, -r.score.skill_match, r.developer.hourly_rate))
	return scored[:top_n]


