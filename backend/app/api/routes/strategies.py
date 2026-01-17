"""
Strategy API routes
"""
from typing import Dict, Any
from fastapi import APIRouter
from ...strategies.registry import StrategyRegistry

router = APIRouter()


@router.get("", response_model=Dict[str, Dict[str, str]])
async def list_strategies():
    """
    Get list of available trading strategies

    Returns dict mapping strategy names to strategy info
    (korean_name, description, detailed_description)
    """
    return StrategyRegistry.list_strategies()
