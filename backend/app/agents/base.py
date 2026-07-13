from abc import ABC, abstractmethod

from app.agents.types import AgentVerdict, QuoteInput


class GuardianAgent(ABC):
    """Every Guardian specialist returns a typed, signed structured result."""

    @abstractmethod
    def evaluate(self, request: QuoteInput) -> AgentVerdict:
        raise NotImplementedError
