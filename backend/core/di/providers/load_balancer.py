from abc import ABC, abstractmethod
from typing import List
import random
from backend.core.di.providers.base_provider import BaseProvider

class LoadBalancingStrategy(ABC):
    @abstractmethod
    def select(self, providers: List[BaseProvider]) -> BaseProvider:
        pass

class RoundRobinStrategy(LoadBalancingStrategy):
    def __init__(self):
        self.index = 0

    def select(self, providers: List[BaseProvider]) -> BaseProvider:
        provider = providers[self.index % len(providers)]
        self.index += 1
        return provider

class RandomStrategy(LoadBalancingStrategy):
    def select(self, providers: List[BaseProvider]) -> BaseProvider:
        return random.choice(providers)

class PriorityStrategy(LoadBalancingStrategy):
    def select(self, providers: List[BaseProvider]) -> BaseProvider:
        # Assuming providers are sorted by priority
        return providers[0]

class LoadBalancer:
    def __init__(self, strategy: LoadBalancingStrategy):
        self.strategy = strategy

    def select(self, providers: List[BaseProvider]) -> BaseProvider:
        return self.strategy.select(providers)