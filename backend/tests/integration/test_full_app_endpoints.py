import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import main as main_module
from app.db import models
from app.db import session as db_session_module
from app.db.session import Base, get_db
from app.routes import scraper as scraper_route
from app.services import agent_runtime, response_cache
from app.services.cpi_calculator import calculate_cpi_for_product


@pytest.fixture()
def full_app_env(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    monkeypatch.setattr(main_module, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(agent_runtime, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(db_session_module, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(main_module, "ensure_startup_catalog", lambda db: {"enabled": True, "seeded": False, "products": 0, "message": "Test mode"})
    monkeypatch.setattr(main_module, "start_db_keepalive", lambda: None)
    monkeypatch.setattr(main_module, "start_daily_scheduler", lambda: None)
    monkeypatch.setattr(agent_runtime, "get_langfuse_client", lambda: None)

    response_cache.invalidate_all()
    main_module.app.dependency_overrides[get_db] = override_get_db

    with TestClient(main_module.app) as client:
        yield client, TestingSessionLocal

    main_module.app.dependency_overrides.clear()
    response_cache.invalidate_all()
    Base.metadata.drop_all(bind=engine)


def _seed_two_scenario_products(SessionLocal):
    db = SessionLocal()
    try:
        p_match = models.Product(
            barcode="8931111111111",
            name="Sữa Rửa Mặt Cetaphil Dịu Lành 500ml",
            category="Skincare",
            guardian_price=100_000,
            cost_price=50_000,
        )
        p_negotiate = models.Product(
            barcode="8932222222222",
            name="Bao Cao Su Durex Invisible Hộp 3 cái",
            category="Health & Wellness",
            guardian_price=120_000,
            cost_price=95_000,
        )
        db.add_all([p_match, p_negotiate])
        db.flush()

        db.add_all(
            [
                models.CompetitorPrice(
                    product_id=p_match.id,
                    competitor_name="Shopee",
                    raw_price=85_000,
                    net_price=85_000,
                    stock_status="IN_STOCK",
                    is_suspicious=False,
                    scrape_cost=0.0,
                ),
                models.CompetitorPrice(
                    product_id=p_negotiate.id,
                    competitor_name="Shopee",
                    raw_price=90_000,
                    net_price=90_000,
                    stock_status="IN_STOCK",
                    is_suspicious=False,
                    scrape_cost=0.0,
                ),
            ]
        )
        db.commit()
        calculate_cpi_for_product(db, p_match.id)
        calculate_cpi_for_product(db, p_negotiate.id)
        return p_match.id, p_negotiate.id
    finally:
        db.close()


def test_root_health_and_pricing_overview(full_app_env):
    client, SessionLocal = full_app_env
    _seed_two_scenario_products(SessionLocal)

    root_res = client.get("/")
    assert root_res.status_code == 200
    root_payload = root_res.json()
    assert root_payload["status"] == "healthy"
    assert "bootstrap" in root_payload

    overview_res = client.get("/api/v1/pricing/overview")
    assert overview_res.status_code == 200
    overview = overview_res.json()
    assert overview["total_sku"] == 2
    assert overview["overpriced_sku"] == 2


def test_agent_run_briefing_kpis_and_hitl_both_action_types(full_app_env):
    client, SessionLocal = full_app_env
    match_id, negotiate_id = _seed_two_scenario_products(SessionLocal)

    run_res = client.post("/api/v1/agent/run", json={"refresh_market_data": False})
    assert run_res.status_code == 202
    task_id = run_res.json()["id"]

    task_res = client.get(f"/api/v1/agent/tasks/{task_id}")
    assert task_res.status_code == 200
    assert task_res.json()["status"] == "Completed"

    briefing_res = client.get("/api/v1/agent/briefing?limit=6")
    assert briefing_res.status_code == 200
    assert len(briefing_res.json()["priority_queue"]) == 2

    kpis_res = client.get("/api/v1/agent/kpis")
    assert kpis_res.status_code == 200
    assert kpis_res.json()["monitored_sku"] == 2
    assert kpis_res.json()["pending_actions"] == 2

    actions_res = client.get("/api/v1/agent/actions?limit=20")
    assert actions_res.status_code == 200
    actions = actions_res.json()
    match_action = next(a for a in actions if a["product_id"] == match_id and a["action_type"] == "AUTO_PRICE_MATCH")
    email_action = next(a for a in actions if a["product_id"] == negotiate_id and a["action_type"] == "SUPPLIER_EMAIL_DRAFT")

    email_payload = json.loads(email_action["data"])
    assert email_payload["recipient"] == "david.pham@reckitt.com"
    assert "Reckitt Benckiser" in email_payload["body"]

    approve_match = client.post(f"/api/v1/agent/actions/{match_action['id']}/approve")
    assert approve_match.status_code == 200

    approve_email = client.post(f"/api/v1/agent/actions/{email_action['id']}/approve")
    assert approve_email.status_code == 200

    # Verify reject flow on a fresh Pending action
    db = SessionLocal()
    try:
        extra_action = models.AgentAction(
            task_id=task_id,
            product_id=match_id,
            action_type="AUTO_PRICE_MATCH",
            description="Test reject action",
            status="Pending",
            data=json.dumps({"new_price": 84_000}),
        )
        db.add(extra_action)
        db.commit()
        extra_id = extra_action.id
    finally:
        db.close()

    reject_res = client.post(f"/api/v1/agent/actions/{extra_id}/reject")
    assert reject_res.status_code == 200
    actions_after = client.get("/api/v1/agent/actions?limit=20").json()
    rejected = next(a for a in actions_after if a["id"] == extra_id)
    assert rejected["status"] == "Rejected"


def test_scraper_trigger_and_branch_samples_from_data_raw(full_app_env, monkeypatch):
    client, SessionLocal = full_app_env
    match_id, _ = _seed_two_scenario_products(SessionLocal)

    from app.scraper import scraper_engine

    monkeypatch.setattr(
        scraper_route,
        "scrape_realtime_competitor_prices",
        lambda db, product_id: scraper_engine.scrape_realtime_competitor_prices(
            db, product_id, force_simulation=True, commit=True
        ),
    )

    trigger_res = client.post("/api/v1/scraper/trigger", json={"product_id": match_id})
    assert trigger_res.status_code == 202
    assert trigger_res.json()["product_id"] == match_id

    samples_res = client.get("/api/v1/scraper/branch-samples")
    assert samples_res.status_code == 200
    samples = samples_res.json()
    assert len(samples) > 0
    assert samples[0]["platform"] == "Shopee"
