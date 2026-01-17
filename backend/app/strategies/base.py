"""
Base strategy class
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any
from ..models.market_data import Bar
from ..models.trade import Order


class BaseStrategy(ABC):
    """Abstract base class for all trading strategies"""

    def __init__(self, parameters: Dict[str, Any]):
        """
        Initialize strategy with parameters

        Args:
            parameters: Strategy-specific parameters
        """
        self.parameters = parameters
        self.name = self.__class__.__name__

    @abstractmethod
    def on_data(self, timestamp: datetime, bars: Dict[str, Bar]) -> List[Order]:
        """
        Called on each time step with current market data

        Args:
            timestamp: Current timestamp
            bars: Dict mapping symbols to current bars

        Returns:
            List of orders to execute
        """
        pass

    def validate_parameters(self) -> bool:
        """
        Validate strategy parameters

        Returns:
            True if parameters are valid

        Raises:
            ValueError if parameters are invalid
        """
        return True

    def get_description(self) -> str:
        """Get strategy description"""
        return f"{self.name} strategy"

    def get_parameters(self) -> Dict[str, Any]:
        """Get strategy parameters"""
        return self.parameters.copy()
