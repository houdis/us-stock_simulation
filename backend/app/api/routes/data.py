"""
Data API routes
"""
from typing import List
from fastapi import APIRouter
from ...core.data_loader import DataLoader

router = APIRouter()
data_loader = DataLoader()


@router.get("/symbols", response_model=List[str])
async def get_available_symbols():
    """
    Get list of available stock symbols

    Returns list of symbols that have data available
    """
    symbols = data_loader.get_available_symbols()
    return sorted(symbols)
