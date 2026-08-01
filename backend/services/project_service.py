import json
import os
import logging
from ..models.project import Project

logger = logging.getLogger(__name__)
PROJECTS_FILE = "backend/database/projects.json"

def save_project(project: Project):
    os.makedirs(os.path.dirname(PROJECTS_FILE), exist_ok=True)
    projects = get_all_projects()
    projects.append(project.dict())
    with open(PROJECTS_FILE, "w", encoding="utf-8") as f:
        json.dump(projects, f, indent=2)

def get_all_projects():
    if not os.path.exists(PROJECTS_FILE):
        return []
    with open(PROJECTS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception as e:
            logger.exception(e)
            return []
