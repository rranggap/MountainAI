from fastapi import APIRouter
from ..models.template import Template
from ..services.template_service import save_template, get_all_templates

router = APIRouter(prefix="/api", tags=["Templates"])

@router.post("/templates")
async def create_template(template: Template):
    save_template(template)
    return {"message": "Template saved"}

@router.get("/templates")
async def list_templates():
    return get_all_templates()