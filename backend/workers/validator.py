from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Type
from backend.workers.task import Task, VideoAnalysisTask, OCRTask, YOLOTask, AudioTask

class TaskValidator(ABC):
    @abstractmethod
    def validate(self, task: Task):
        pass

class VideoValidator(TaskValidator):
    def validate(self, task: VideoAnalysisTask):
        if not task.video_path or not Path(task.video_path).exists():
            raise ValueError(f"Task {task.id}: Invalid video_path {task.video_path}")
        if not task.analysis_id:
            raise ValueError(f"Task {task.id}: Missing analysis_id")

class OCRValidator(TaskValidator):
    def validate(self, task: OCRTask):
        if not task.image_path or not Path(task.image_path).exists():
            raise ValueError(f"Task {task.id}: Invalid image_path {task.image_path}")

class YOLOValidator(TaskValidator):
    def validate(self, task: YOLOTask):
        if not task.image_path or not Path(task.image_path).exists():
            raise ValueError(f"Task {task.id}: Invalid image_path {task.image_path}")

class AudioValidator(TaskValidator):
    def validate(self, task: AudioTask):
        if not task.audio_path or not Path(task.audio_path).exists():
            raise ValueError(f"Task {task.id}: Invalid audio_path {task.audio_path}")

class ValidatorFactory:
    _validators: Dict[Type[Task], TaskValidator] = {}

    @classmethod
    def register(cls, task_type: Type[Task], validator: TaskValidator):
        cls._validators[task_type] = validator

    @classmethod
    def get_validator(cls, task: Task) -> TaskValidator:
        validator = cls._validators.get(type(task))
        if not validator:
            raise ValueError(f"No validator registered for {type(task).__name__}")
        return validator

# Auto-register
ValidatorFactory.register(VideoAnalysisTask, VideoValidator())
ValidatorFactory.register(OCRTask, OCRValidator())
ValidatorFactory.register(YOLOTask, YOLOValidator())
ValidatorFactory.register(AudioTask, AudioValidator())