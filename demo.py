from __future__ import annotations

from tabulate import tabulate

from aitm.models import Developer, Project, PastProject
from aitm.matching import rank_developers


def sample_developers():
	return [
		Developer(
			developerID="dev-001",
			skills=["Python", "PyTorch", "NLP", "MLOps"],
			expertiseLevel="Senior",
			experienceYears=6,
			projectHistory=[
				PastProject(project_name="Chatbot", domain_tags=["nlp"], rating=4.6, success_metric=0.9),
				PastProject(project_name="Vision QA", domain_tags=["computer vision"], rating=4.8, success_metric=0.85),
			],
			hourlyRate=90,
			availability="Project-based",
			avg_rating=4.7,
		),
		Developer(
			developerID="dev-002",
			skills=["TensorFlow", "Keras", "Computer Vision"],
			expertiseLevel="Mid-Level",
			experienceYears=3,
			projectHistory=[
				PastProject(project_name="Detection", domain_tags=["computer vision"], rating=4.2, success_metric=0.8),
			],
			hourlyRate=60,
			availability="Full-time",
			avg_rating=4.4,
		),
		Developer(
			developerID="dev-003",
			skills=["Scikit-learn", "Recommendation Systems", "Python"],
			expertiseLevel="Senior",
			experienceYears=7,
			projectHistory=[
				PastProject(project_name="Recsys", domain_tags=["recommendation systems"], rating=4.9, success_metric=0.95),
			],
			hourlyRate=110,
			availability="Part-time",
			avg_rating=4.9,
		),
		Developer(
			developerID="dev-004",
			skills=["Reinforcement Learning", "PyTorch", "Computer Vision"],
			expertiseLevel="Expert",
			experienceYears=10,
			projectHistory=[
				PastProject(project_name="RL Control", domain_tags=["reinforcement learning"], rating=4.5, success_metric=0.88),
			],
			hourlyRate=150,
			availability="Project-based",
			avg_rating=4.6,
		),
		Developer(
			developerID="dev-005",
			skills=["NLP", "TensorFlow", "Keras"],
			expertiseLevel="Mid-Level",
			experienceYears=4,
			projectHistory=[
				PastProject(project_name="Summarizer", domain_tags=["nlp"], rating=4.3, success_metric=0.82),
			],
			hourlyRate=70,
			availability="Full-time",
			avg_rating=4.5,
		),
	]


def sample_project():
	return Project(
		projectID="proj-101",
		requiredSkills=["NLP", "PyTorch"],
		complexity="High",
		budgetRange="$8k - $16k",
		durationEstimate="6 weeks",
		deliverables=["Trained model", "API integration"],
		requiredExpertiseLevel="Mid-Level",
	)


def main():
	developers = sample_developers()
	project = sample_project()
	results = rank_developers(developers, project, top_n=5)
	rows = []
	for r in results:
		rows.append([
			r.developer.developer_id,
			r.developer.expertise_level,
			r.developer.hourly_rate,
			", ".join(r.developer.skills),
			f"{r.score.total:.3f}",
			f"skill={r.score.skill_match:.2f}",
			f"exp={r.score.experience:.2f}",
			f"lvl={r.score.expertise_alignment:.2f}",
			f"pref={r.score.preference:.2f}",
		])

	print("Top developer matches for project proj-101")
	print(tabulate(rows, headers=["DevID", "Level", "Rate", "Skills", "Total", "Skill", "Exp", "Lvl", "Pref"]))


if __name__ == "__main__":
	main()


