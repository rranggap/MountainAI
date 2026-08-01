import json
import uuid
from decimal import Decimal
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict
from dataclasses import asdict, is_dataclass

class TaskSerializer:
    @staticmethod
    def serialize(obj: Any) -> Any:
        # Pydantic support
        if hasattr(obj, "__pydantic_model__"):
            return {k: TaskSerializer.serialize(v) for k, v in obj.dict().items()}
        # Scientific/AI types
        try:
            import numpy as np
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            if isinstance(obj, np.generic):
                return obj.item()
        except ImportError:
            pass
        try:
            import torch
            if isinstance(obj, torch.Tensor):
                return obj.detach().cpu().numpy().tolist()
        except ImportError:
            pass
        try:
            from PIL import Image
            if isinstance(obj, Image.Image):
                import base64
                import io
                buffered = io.BytesIO()
                obj.save(buffered, format=obj.format or "PNG")
                return base64.b64encode(buffered.getvalue()).decode("utf-8")
        except ImportError:
            pass

        if isinstance(obj, (datetime,)):
            return obj.isoformat()
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, Path):
            return str(obj)
        if isinstance(obj, uuid.UUID):
            return str(obj)
        if isinstance(obj, Decimal):
            return float(obj)
        if isinstance(obj, bytes):
            return obj.decode("utf-8", errors="replace")
        if isinstance(obj, (set, tuple)):
            return [TaskSerializer.serialize(v) for v in obj]
        if is_dataclass(obj):
            return {k: TaskSerializer.serialize(v) for k, v in asdict(obj).items()}
        if isinstance(obj, dict):
            return {k: TaskSerializer.serialize(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [TaskSerializer.serialize(v) for v in obj]
        return obj

    @staticmethod
    def to_json(obj: Any) -> str:
        return json.dumps(TaskSerializer.serialize(obj))

    @staticmethod
    def from_dict(data: Dict[str, Any], cls: Any) -> Any:
        # Simple recursive reconstruction for dataclasses
        if is_dataclass(cls):
            fields = cls.__dataclass_fields__
            init_args = {}
            for field_name, field_info in fields.items():
                if field_name in data:
                    val = data[field_name]
                    field_type = field_info.type
                    # Handle nested dataclasses
                    if is_dataclass(field_type) and isinstance(val, dict):
                        init_args[field_name] = TaskSerializer.from_dict(val, field_type)
                    # Handle datetime
                    elif field_type is datetime and isinstance(val, str):
                        init_args[field_name] = datetime.fromisoformat(val)
                    else:
                        init_args[field_name] = val
            return cls(**init_args)
        return data