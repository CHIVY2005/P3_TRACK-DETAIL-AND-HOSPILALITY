import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.agents.shared.runtime_support import shutdown_langfuse
from app.db.session import Base, SessionLocal, engine
from app.routes import products, pricing, alerts, scraper, agent, sync
from app.services.daily_scheduler import start_daily_scheduler, stop_daily_scheduler
from app.services.db_keepalive import start_db_keepalive, stop_db_keepalive
from app.services.startup_bootstrap import ensure_startup_catalog

logger = logging.getLogger(__name__)

# Create database tables automatically for the hackathon environment.
# This ensures that once the user runs the project, the tables are auto-created.
Base.metadata.create_all(bind=engine)


def _ensure_scrape_cost_column():
    """Add + backfill competitor_prices.scrape_cost on pre-existing DBs (create_all won't alter)."""
    from sqlalchemy import inspect, text
    from app.config import get_scrape_cost_for

    inspector = inspect(engine)
    if "competitor_prices" not in inspector.get_table_names():
        return
    columns = {col["name"] for col in inspector.get_columns("competitor_prices")}
    if "scrape_cost" in columns:
        return

    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE competitor_prices ADD COLUMN scrape_cost FLOAT DEFAULT 0.0 NOT NULL"))
        names = [r[0] for r in conn.execute(text("SELECT DISTINCT competitor_name FROM competitor_prices"))]
        for name in names:
            conn.execute(
                text("UPDATE competitor_prices SET scrape_cost = :cost WHERE competitor_name = :name"),
                {"cost": get_scrape_cost_for(name), "name": name},
            )


_ensure_scrape_cost_column()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for real-time pricing tracking, competitor index (CPI) calculations and automated price alerts.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

from fastapi.middleware.gzip import GZipMiddleware

# CORS configuration - allow all origins for easy hackathon integration,
# but can be restricted using env variables.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Enable Gzip compression to optimize transfer speeds for large payloads
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Register API Routers
app.include_router(products.router, prefix=f"{settings.API_V1_STR}/products", tags=["Products"])
app.include_router(pricing.router, prefix=f"{settings.API_V1_STR}/pricing", tags=["Pricing & CPI"])
app.include_router(alerts.router, prefix=f"{settings.API_V1_STR}/alerts", tags=["Alerts"])
app.include_router(scraper.router, prefix=f"{settings.API_V1_STR}/scraper", tags=["Scraper Controls"])
app.include_router(agent.router, prefix=f"{settings.API_V1_STR}/agent", tags=["AI Agent Workspace"])
app.include_router(sync.router, prefix="/api", tags=["Sync"])


@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        app.state.bootstrap_status = ensure_startup_catalog(db)
        logger.info("Catalog bootstrap: %s", app.state.bootstrap_status["message"])
    except Exception as exc:
        db.rollback()
        logger.exception("Catalog bootstrap failed")
        app.state.bootstrap_status = {
            "enabled": settings.AUTO_SEED_DEMO,
            "seeded": False,
            "error": str(exc),
            "message": "Catalog bootstrap failed; use the seed endpoint to recover.",
        }
    finally:
        db.close()
    start_db_keepalive()
    start_daily_scheduler()


@app.on_event("shutdown")
def on_shutdown():
    stop_db_keepalive()
    stop_daily_scheduler()
    shutdown_langfuse()

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "project": settings.PROJECT_NAME,
        "docs": "/docs",
        "version": "1.0.0",
        "bootstrap": getattr(app.state, "bootstrap_status", None),
    }
