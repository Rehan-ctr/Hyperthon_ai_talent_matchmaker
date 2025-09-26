from __future__ import annotations

from typing import Dict, Iterable, List, Set, Tuple


# Canonical taxonomy. Keys are canonical names; values include synonyms/aliases.
SKILL_TAXONOMY: Dict[str, Set[str]] = {
	"python": {"python"},
	"pytorch": {"pytorch", "torch"},
	"tensorflow": {"tensorflow", "tf"},
	"keras": {"keras"},
	"scikit-learn": {"scikit-learn", "sklearn"},
	"nlp": {"nlp", "natural language processing", "llm", "language models"},
	"computer vision": {"computer vision", "cv", "opencv"},
	"reinforcement learning": {"reinforcement learning", "rl"},
	"mlops": {"mlops", "ml ops", "ml engineering", "ml pipelines"},
	"data engineering": {"data engineering", "etl", "elt", "airflow"},
	"time series": {"time series", "forecasting"},
	"recommendation systems": {"recommendation systems", "recsys"},
	"bayesian methods": {"bayesian methods", "bayesian"},
}


CANONICAL_SYNONYM_TO_KEY: Dict[str, str] = {}
for key, synonyms in SKILL_TAXONOMY.items():
	for s in synonyms | {key}:
		CANONICAL_SYNONYM_TO_KEY[s.lower()] = key


def canonicalize_skill_name(name: str) -> str:
	key = CANONICAL_SYNONYM_TO_KEY.get(name.lower().strip())
	return key if key is not None else name.lower().strip()


def canonicalize_skills(skills: Iterable[str]) -> List[str]:
	return sorted({canonicalize_skill_name(s) for s in skills if s and s.strip()})


def jaccard_similarity(a: Iterable[str], b: Iterable[str]) -> float:
	set_a = set(canonicalize_skills(a))
	set_b = set(canonicalize_skills(b))
	if not set_a and not set_b:
		return 0.0
	intersection = len(set_a & set_b)
	union = len(set_a | set_b)
	return intersection / union if union else 0.0


EXPERTISE_ORDER: Dict[str, int] = {
	"Junior": 0,
	"Mid-Level": 1,
	"Senior": 2,
	"Expert": 3,
}


def expertise_meets_requirement(dev_level: str, min_level: str) -> Tuple[bool, int]:
	dev_rank = EXPERTISE_ORDER.get(dev_level, -1)
	min_rank = EXPERTISE_ORDER.get(min_level, -1)
	return (dev_rank >= min_rank, dev_rank - min_rank)


