"""
Backtest API routes
"""
from datetime import datetime
import logging
from fastapi import APIRouter, HTTPException
from ...api.schemas.backtest import BacktestRequest
from ...models.backtest import BacktestResult
from ...core.data_loader import DataLoader
from ...engine.backtest_engine import BacktestEngine
from ...strategies.registry import StrategyRegistry

# Setup logging
logger = logging.getLogger(__name__)

router = APIRouter()
data_loader = DataLoader()
backtest_engine = BacktestEngine(data_loader)


@router.post("/run")
async def run_backtest(request: BacktestRequest):
    """
    Run a backtest with the specified strategy and parameters

    Returns backtest results including metrics, equity curve, and trades
    """
    try:
        # Parse dates
        start_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        end_date = datetime.strptime(request.end_date, "%Y-%m-%d")

        # Validate dates
        if start_date >= end_date:
            raise HTTPException(status_code=400, detail="start_date must be before end_date")

        # Get strategy
        strategy = StrategyRegistry.get_strategy(
            request.strategy.strategy_type,
            request.strategy.parameters
        )

        # Determine which symbols to load
        symbols = []
        if 'symbol' in request.strategy.parameters:
            symbols.append(request.strategy.parameters['symbol'])
        elif 'symbols' in request.strategy.parameters:
            symbols.extend(request.strategy.parameters['symbols'])
        else:
            raise HTTPException(status_code=400, detail="Strategy must specify 'symbol' or 'symbols'")

        # Run backtest
        result = backtest_engine.run(
            strategy=strategy,
            symbols=symbols,
            start_date=start_date,
            end_date=end_date,
            initial_capital=request.initial_capital
        )

        # Check if backtest failed
        if not result.success:
            logger.error(f"Backtest failed: {result.error}")
            raise HTTPException(status_code=500, detail=result.error)

        # Return successful result (use model_dump for Pydantic V2)
        return result.model_dump()

    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"서버 오류가 발생했습니다: {str(e)}")
