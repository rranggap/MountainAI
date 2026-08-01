class ProgressStrategy:
    def __init__(self, total_steps: int):
        self.total_steps = total_steps
        self.completed_steps = 0

    def next(self) -> float:
        self.completed_steps += 1
        if self.total_steps <= 0:
            return 0.0
        return (self.completed_steps / self.total_steps) * 100.0