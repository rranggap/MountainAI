from fastapi import APIRouter
from ..models.project import Project
from ..services.project_service import save_project, get_all_projects

router = APIRouter(prefix="/api", tags=["Projects"])

@router.post("/projects")
async def create_project(project: Project):
    save_project(project)
    return {"message": "Project created"}

@router.get("/projects")
async def list_projects():
    return get_all_projects()