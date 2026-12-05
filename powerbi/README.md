# Power BI Analytics & Star Schema — Guardian Pricing OS

This directory holds Power BI (`.pbix`) semantic models and executive dashboards for **Guardian Pricing OS (`AABW26-RHP3`)**.

## Star Schema Data Model

Connect Power BI Desktop to the processed datasets in `../data/processed/` (or the live PostgreSQL/SQLite tables):

### Dimension Table: `sku_master` (`data/processed/sku_master.csv`)
- **Primary Key:** `product_id` (and `barcode` / EAN-13 stored as `Text` to preserve leading zeros)
- **Attributes:** `sku_name`, `category`, `brand`, `cost_price`, `guardian_price`, `target_margin_pct`, `min_margin_pct`

### Fact Table: `price_history` (`data/processed/competitor_mock.csv` / DB `price_history`)
- **Foreign Key:** `product_id` (`Many:1` relationship to `sku_master[product_id]`)
- **Attributes:** `competitor_name` (Shopee, Lazada, TikTok Shop, GrabMart, Hasaki, Pharmacity), `raw_price`, `discount`, `net_price`, `stock_status`, `is_suspicious`, `scraped_at`

## Key DAX KPIs

```dax
-- Omnichannel Competitive Price Index (CPI)
Omnichannel CPI =
DIVIDE(
    AVERAGE(sku_master[guardian_price]),
    AVERAGE(price_history[net_price]),
    1
)

-- Severe Undercut Count (>20% below Guardian price)
Severe Undercut SKUs =
CALCULATE(
    DISTINCTCOUNT(price_history[product_id]),
    FILTER(
        price_history,
        price_history[net_price] < RELATED(sku_master[guardian_price]) * 0.80
            && price_history[is_suspicious] = FALSE()
    )
)

-- Gross Margin Protection (%)
Gross Margin % =
DIVIDE(
    SUMX(sku_master, sku_master[guardian_price] - sku_master[cost_price]),
    SUM(sku_master[guardian_price]),
    0
)
```

## Recommended Dashboard Views
1. **Omnichannel Executive Overview:** CPI gauge by channel, margin protection rate, and active severe-undercut alerts.
2. **Channel Competitiveness Matrix:** Heatmap of `competitor_name` vs. `category` highlighting `>10%` CPI deviations and `>20%` severe undercuts.
3. **HITL Governance & Margin Guardrail Audit:** Tracking `PENDING` -> `APPROVED` / `REJECTED` pricing actions and anomaly-filtered (`>50%` jump) observations.

