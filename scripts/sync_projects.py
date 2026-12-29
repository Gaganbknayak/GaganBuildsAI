#!/usr/bin/env python3
"""Refresh curated portfolio entries from the GitHub REST API."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "projects.json"
OWNER = "Gaganbknayak"
IMAGE_EXTENSIONS = {".gif", ".jpeg", ".jpg", ".png", ".webp"}

PROJECTS = [
    {
        "repo": "GenAIStudio",
        "name": "GenAIStudio",
        "category": "Generative AI",
        "description": (
            "Interactive educational dashboard and lab comparing generative and "
            "discriminative models, with OOD probes, synthetic 2D data, autoregressive "
            "text sampling, digit synthesis, and feature-correlation demonstrations"
        ),
        "featured": True,
        "order": 1,
        "technologies": [
            "Python",
            "FastAPI",
            "NumPy",
            "scikit-learn",
            "Matplotlib",
            "JavaScript",
            "HTML",
            "CSS",
        ],
        "previewAlt": "GenAIStudio interactive generative and discriminative model dashboard",
    },
    {
        "repo": "VisionSeq-AI",
        "name": "VisionSeq AI",
        "category": "AI systems",
        "featured": True,
        "order": 2,
        "technologies": ["PyTorch", "FastAPI", "CNN", "RNN", "LSTM", "GRU"],
        "previewAlt": "VisionSeq AI CNN and recurrent forecasting dashboard",
        "imageCandidates": ["images/visionseq-dashboard.png"],
    },
    {
        "repo": "NeuroLab_AI_Project",
        "name": "NeuroLab AI",
        "category": "Deep learning",
        "featured": True,
        "order": 3,
        "technologies": ["FastAPI", "NumPy", "Neural networks"],
        "previewAlt": "NeuroLab AI interactive neural-network dashboard",
        "imageCandidates": ["docs/images/neuron-dashboard.png"],
    },
    {
        "repo": "SupervisedLearning_Studio_Lab",
        "name": "Supervised Learning Studio",
        "category": "Machine learning",
        "featured": True,
        "order": 4,
        "technologies": ["FastAPI", "scikit-learn", "Chart.js"],
        "previewAlt": "Supervised Learning Studio dashboard preview",
        "imageCandidates": ["assets/dashboard-preview.png"],
    },
    {
        "repo": "UnsupervisedLearning_Studio_Lab",
        "name": "Unsupervised Learning Studio",
        "category": "Machine learning",
        "featured": True,
        "order": 5,
        "technologies": ["K-Means", "PCA", "scikit-learn"],
        "previewAlt": "Unsupervised Learning Studio dashboard preview",
        "imageCandidates": ["docs/dashboard-preview.png"],
    },
    {
        "repo": "End-to-End-Data-Pipeline",
        "name": "End-to-End Data Pipeline",
        "category": "Data engineering",
        "featured": True,
        "order": 6,
        "technologies": ["Jupyter", "Data pipeline", "SQL"],
        "previewAlt": "",
        "visual": "pipeline",
    },
    {
        "repo": "car_price_prediction_Using_ML",
        "name": "Car Price Prediction",
        "category": "Applied machine learning",
        "featured": False,
        "order": 1,
        "technologies": ["Python", "scikit-learn", "Streamlit"],
        "previewAlt": "",
    },
]


def api_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GaganBuildsAI-portfolio-sync",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_json(url: str, headers: dict[str, str]) -> dict:
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"GitHub API returned HTTP {exc.code} for {url}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach the GitHub API: {exc.reason}") from exc
    if not isinstance(data, dict):
        raise RuntimeError(f"GitHub API returned an unexpected response for {url}")
    return data


def find_preview(repo: str, branch: str, preferences: list[str], headers: dict[str, str]) -> str:
    tree_url = f"https://api.github.com/repos/{OWNER}/{repo}/git/trees/{quote(branch, safe='')}?recursive=1"
    tree = get_json(tree_url, headers)
    paths = [
        item["path"]
        for item in tree.get("tree", [])
        if item.get("type") == "blob"
        and Path(item.get("path", "")).suffix.lower() in IMAGE_EXTENSIONS
    ]
    path_by_lowercase = {path.lower(): path for path in paths}
    for preferred in preferences:
        if preferred.lower() in path_by_lowercase:
            return path_by_lowercase[preferred.lower()]

    def rank(path: str) -> tuple[int, int, str]:
        filename = Path(path).name.lower()
        if filename == "dashboard.png":
            priority = 0
        elif filename in {"dashboard-preview.png", "preview.png"}:
            priority = 1
        elif "dashboard" in filename:
            priority = 2
        elif "preview" in filename:
            priority = 3
        else:
            priority = 4
        return priority, path.count("/"), path.lower()

    candidates = [path for path in paths if re.search(r"(dashboard|preview)", Path(path).name, re.I)]
    return min(candidates, key=rank) if candidates else ""


def build_projects(headers: dict[str, str]) -> dict:
    projects = []
    for definition in PROJECTS:
        repo = definition["repo"]
        metadata = get_json(f"https://api.github.com/repos/{OWNER}/{repo}", headers)
        if metadata.get("private"):
            raise RuntimeError(f"{OWNER}/{repo} is private and cannot be published in the portfolio")
        branch = metadata.get("default_branch")
        if not branch:
            raise RuntimeError(f"{OWNER}/{repo} has no default branch")
        image_path = find_preview(
            repo, branch, definition.get("imageCandidates", []), headers
        )
        image_url = ""
        if image_path:
            encoded_path = "/".join(quote(part, safe="") for part in image_path.split("/"))
            image_url = (
                f"https://raw.githubusercontent.com/{OWNER}/{repo}/"
                f"{quote(branch, safe='')}/{encoded_path}"
            )
        projects.append(
            {
                "name": definition["name"],
                "fullName": metadata["full_name"],
                "url": metadata["html_url"],
                "homepage": metadata.get("homepage") or "",
                "description": (
                    definition.get("description")
                    or metadata.get("description")
                    or ""
                ),
                "category": definition["category"],
                "topics": sorted(metadata.get("topics") or []),
                "technologies": definition["technologies"],
                "featured": definition["featured"],
                "order": definition["order"],
                "defaultBranch": branch,
                "imagePath": image_path,
                "imageUrl": image_url,
                "previewAlt": definition["previewAlt"],
                "visual": definition.get("visual", ""),
            }
        )
    result = {"schemaVersion": 1, "projects": projects}
    validate_projects(result)
    return result


def validate_projects(data: dict) -> None:
    if data.get("schemaVersion") != 1 or not isinstance(data.get("projects"), list):
        raise ValueError("projects.json must use schemaVersion 1 and contain a projects array")
    seen = set()
    required = {
        "name", "fullName", "url", "homepage", "description", "category", "topics",
        "technologies", "featured", "order", "defaultBranch", "imagePath", "imageUrl",
        "previewAlt", "visual",
    }
    for project in data["projects"]:
        if not isinstance(project, dict) or not required.issubset(project):
            raise ValueError("Each project must contain all required portfolio fields")
        if project["fullName"] in seen:
            raise ValueError(f"Duplicate repository entry: {project['fullName']}")
        seen.add(project["fullName"])
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", project["fullName"]):
            raise ValueError(f"Invalid repository name: {project['fullName']}")
        if not project["name"] or not project["description"] or not project["category"]:
            raise ValueError(f"{project['fullName']} is missing display metadata")
        if not isinstance(project["topics"], list) or not isinstance(project["technologies"], list):
            raise ValueError(f"{project['fullName']} topics and technologies must be arrays")
        if project["url"] != f"https://github.com/{project['fullName']}":
            raise ValueError(f"{project['fullName']} has an unexpected repository URL")
        if project["imageUrl"] and not project["imageUrl"].startswith(
            "https://raw.githubusercontent.com/"
        ):
            raise ValueError(f"{project['fullName']} has an unsupported preview image URL")


def write_projects(data: dict) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="\n", dir=OUTPUT.parent, delete=False
    ) as temporary:
        json.dump(data, temporary, ensure_ascii=False, indent=2)
        temporary.write("\n")
        temp_path = Path(temporary.name)
    temp_path.replace(OUTPUT)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate projects.json without making network requests",
    )
    args = parser.parse_args()
    try:
        if args.check:
            validate_projects(json.loads(OUTPUT.read_text(encoding="utf-8")))
        else:
            write_projects(build_projects(api_headers()))
    except (OSError, json.JSONDecodeError, RuntimeError, ValueError) as exc:
        print(f"Project sync failed: {exc}", file=sys.stderr)
        return 1
    print("projects.json is valid" if args.check else f"Updated {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
