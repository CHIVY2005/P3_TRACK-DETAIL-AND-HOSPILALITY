# Power BI Analytics & Star Schema — Guardian Pricing OS

This directory holds Power BI semantic model definitions, DAX measures (`dax_measures.dax`), and clean Star Schema exports (`powerbi/data/`) for **Guardian Pricing OS (`AABW26-RHP3`)**.

Run `python scripts/export_powerbi_star_schema.py` from the repository root to refresh the Star Schema CSVs (`dim_products.csv`, `fact_competitor_prices.csv`, `fact_agent_actions.csv`) from `data/processed/` and the local SQLite/PostgreSQL database.

## Star Schema Data Model

Connect Power BI Desktop to the exported tables in `powerbi/data/` (or directly to `../data/processed/` and the live SQLite/PostgreSQL ORM tables `products`, `competitor_prices`, `agent_actions`):

### Dimension Table: `dim_products` (`powerbi/data/dim_products.csv` | `sku_master.csv` | DB `products`)
- **Primary Key:** `id` (integer; plus `barcode` / EAN-13 stored strictly as `Text` to preserve leading zeros)
- **Attributes:** `name`, `category`, `guardian_price`, `cost_price`, `image_url`, `description`

### Fact Table 1: `fact_competitor_prices` (`powerbi/data/fact_competitor_prices.csv` | `competitor_mock.csv` | DB `competitor_prices`)
- **Foreign Key:** `product_id` (`Many:1` relationship to `dim_products[id]`)
- **Attributes:** `competitor_name` (`Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki`, `Pharmacity`), `raw_price`, `discount`, `net_price`, `stock_status`, `is_suspicious`, `voucher_details`, `promo_mechanics`, `url`, `scraped_at`

### Fact Table 2: `fact_agent_actions` (`powerbi/data/fact_agent_actions.csv` | DB `agent_actions`)
- **Foreign Key:** `product_id` (`Many:1` relationship to `dim_products[id]`)
- **Attributes:** `id`, `task_id`, `action_type` (`AUTO_PRICE_MATCH`, `SUPPLIER_EMAIL_DRAFT`), `description`, `status` (`Pending`, `Approved`, `Rejected`, `Executed`), `created_at`

## Key DAX KPIs (Verified in `dax_measures.dax`)

```dax
-- Omnichannel Competitive Price Index (CPI, Equilibrium = 100.0)
Omnichannel CPI =
AVERAGEX(
    FILTER(
        fact_competitor_prices,
        fact_competitor_prices[is_suspicious] = FALSE()
            && fact_competitor_prices[stock_status] <> "OUT_OF_STOCK"
            && NOT(ISBLANK(fact_competitor_prices[net_price]))
            && fact_competitor_prices[net_price] > 0
    ),
    DIVIDE(
        RELATED(dim_products[guardian_price]),
        fact_competitor_prices[net_price],
        1
    ) * 100
)

-- Severe Undercut SKUs (>20% below Guardian price, excluding OOS & anomalies)
Severe Undercut SKUs =
CALCULATE(
    DISTINCTCOUNT(fact_competitor_prices[product_id]),
    FILTER(
        fact_competitor_prices,
        fact_competitor_prices[is_suspicious] = FALSE()
            && fact_competitor_prices[stock_status] <> "OUT_OF_STOCK"
            && NOT(ISBLANK(fact_competitor_prices[net_price]))
            && fact_competitor_prices[net_price] > 0
            && fact_competitor_prices[net_price] < RELATED(dim_products[guardian_price]) * 0.80
    )
)

-- Gross Margin Protection (%)
Gross Margin % =
DIVIDE(
    SUMX(dim_products, dim_products[guardian_price] - dim_products[cost_price]),
    SUM(dim_products[guardian_price]),
    0
) * 100
```

## Recommended Dashboard Views
1. **Omnichannel Executive Overview:** CPI gauge by channel (equilibrium `100.0`), gross margin protection rate (`>= 15%` floor), and active severe-undercut SKUs.
2. **Channel Competitiveness Matrix:** Heatmap of `competitor_name` vs. `category` highlighting `±10%` CPI deviations (`<90` / `>110`) and `>20%` severe undercuts.
3. **HITL Governance & Margin Guardrail Audit:** Tracking `Pending` -> `Approved` / `Rejected` pricing actions and anomaly-filtered (`>50%` jump) observations.
