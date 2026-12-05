import csv
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
POWERBI_DATA_DIR = ROOT_DIR / "powerbi" / "data"

sys.path.insert(0, str(BACKEND_DIR))


def export_star_schema() -> dict:
    """Export clean Power BI Star Schema CSVs (dim_products, fact_competitor_prices, fact_agent_actions)."""
    os.makedirs(POWERBI_DATA_DIR, exist_ok=True)

    from app.db import models
    from app.db.session import SessionLocal

    db = SessionLocal()
    try:
        products = db.query(models.Product).order_by(models.Product.id.asc()).all()
        prices = db.query(models.CompetitorPrice).order_by(models.CompetitorPrice.id.asc()).all()
        actions = db.query(models.AgentAction).order_by(models.AgentAction.id.asc()).all()

        dim_products_path = POWERBI_DATA_DIR / "dim_products.csv"
        fact_prices_path = POWERBI_DATA_DIR / "fact_competitor_prices.csv"
        fact_actions_path = POWERBI_DATA_DIR / "fact_agent_actions.csv"

        if products:
            with open(dim_products_path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=["id", "barcode", "name", "category", "guardian_price", "cost_price", "image_url", "description"],
                )
                writer.writeheader()
                for p in products:
                    writer.writerow(
                        {
                            "id": p.id,
                            "barcode": str(p.barcode),
                            "name": p.name,
                            "category": p.category,
                            "guardian_price": p.guardian_price,
                            "cost_price": p.cost_price,
                            "image_url": p.image_url or "",
                            "description": p.description or "",
                        }
                    )
        else:
            # Fallback to processed CSV if DB is empty
            src_sku = PROCESSED_DIR / "sku_master.csv"
            dim_products_path.write_text(src_sku.read_text(encoding="utf-8"), encoding="utf-8")

        if prices:
            with open(fact_prices_path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "id",
                        "product_id",
                        "competitor_name",
                        "raw_price",
                        "discount",
                        "net_price",
                        "stock_status",
                        "is_suspicious",
                        "voucher_details",
                        "promo_mechanics",
                        "url",
                        "scrape_cost",
                        "scraped_at",
                    ],
                )
                writer.writeheader()
                for cp in prices:
                    writer.writerow(
                        {
                            "id": cp.id,
                            "product_id": cp.product_id,
                            "competitor_name": cp.competitor_name,
                            "raw_price": "" if cp.raw_price is None else cp.raw_price,
                            "discount": cp.discount or 0.0,
                            "net_price": "" if cp.net_price is None else cp.net_price,
                            "stock_status": cp.stock_status,
                            "is_suspicious": cp.is_suspicious,
                            "voucher_details": cp.voucher_details or "",
                            "promo_mechanics": cp.promo_mechanics or "",
                            "url": cp.url or "",
                            "scrape_cost": cp.scrape_cost or 0.0,
                            "scraped_at": cp.scraped_at.isoformat() if cp.scraped_at else "",
                        }
                    )
        else:
            src_prices = PROCESSED_DIR / "competitor_mock.csv"
            fact_prices_path.write_text(src_prices.read_text(encoding="utf-8"), encoding="utf-8")

        with open(fact_actions_path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["id", "task_id", "product_id", "action_type", "description", "status", "created_at"],
            )
            writer.writeheader()
            for act in actions:
                writer.writerow(
                    {
                        "id": act.id,
                        "task_id": act.task_id,
                        "product_id": act.product_id,
                        "action_type": act.action_type,
                        "description": act.description,
                        "status": act.status,
                        "created_at": act.created_at.isoformat() if act.created_at else "",
                    }
                )

        return {
            "dim_products": len(products),
            "fact_competitor_prices": len(prices),
            "fact_agent_actions": len(actions),
            "output_dir": str(POWERBI_DATA_DIR),
        }
    finally:
        db.close()


if __name__ == "__main__":
    summary = export_star_schema()
    print(f"Exported Power BI Star Schema to {summary['output_dir']}: {summary}")

