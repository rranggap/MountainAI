from typing import Any, Type, Dict

class InstanceFactory:
    @staticmethod
    def create(cls_type: Type[Any], kwargs: Dict[str, Any]) -> Any:
        instance = cls_type(**kwargs)
        
        if hasattr(instance, "initialize"):
            instance.initialize()
            
        return instance
