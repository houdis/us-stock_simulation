"""
FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from .config import API_V1_PREFIX, PROJECT_NAME, VERSION, ALLOWED_ORIGINS, BASE_DIR
from .api.routes import backtest, data, strategies

# Create FastAPI app
app = FastAPI(
    title=PROJECT_NAME,
    version=VERSION,
    description="Backtesting system for US stock trading strategies"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(backtest.router, prefix=f"{API_V1_PREFIX}/backtest", tags=["backtest"])
app.include_router(data.router, prefix=f"{API_V1_PREFIX}/data", tags=["data"])
app.include_router(strategies.router, prefix=f"{API_V1_PREFIX}/strategies", tags=["strategies"])

# Mount static files
frontend_path = BASE_DIR / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path / "static")), name="static")


@app.get("/")
async def root():
    """Serve the main HTML page"""
    html_path = frontend_path / "index.html"
    if html_path.exists():
        return FileResponse(html_path)
    return {"message": "US Stock Backtesting System API", "version": VERSION}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "version": VERSION}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
