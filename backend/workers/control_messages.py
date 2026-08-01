from dataclasses import dataclass

@dataclass
class ControlMessage:
    pass

@dataclass
class ShutdownMessage(ControlMessage):
    pass

@dataclass
class PauseMessage(ControlMessage):
    pass

@dataclass
class ResumeMessage(ControlMessage):
    pass

@dataclass
class ReloadMessage(ControlMessage):
    pass