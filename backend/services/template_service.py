import json
import os
import logging
from backend.models.template import Template
from backend.logging_config import logger

TEMPLATES_FILE = "backend/database/templates.json"

def save_template(template: Template):
    os.makedirs(os.path.dirname(TEMPLATES_FILE), exist_ok=True)
    templates = get_all_templates()
    templates.append(template.dict())
    with open(TEMPLATES_FILE, "w", encoding="utf-8") as f:
        json.dump(templates, f, indent=2)

def get_all_templates():
    if not os.path.exists(TEMPLATES_FILE):
        return []
    with open(TEMPLATES_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception as e:
            logger.exception(e)
            return []
