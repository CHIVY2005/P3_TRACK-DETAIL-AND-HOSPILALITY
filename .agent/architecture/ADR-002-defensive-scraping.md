# ADR-002: Defensive Omnichannel Scraping & Statistical Anomaly Filtering

- **Status:** Accepted
- **Project:** `guardian-pricing-os` (`AABW26-RHP3`)

## Context
E-commerce marketplaces (Shopee, Lazada, TikTok Shop, GrabMart) employ aggressive anti-bot protections, dynamic JS rendering, and frequent DOM changes, whereas pharmacy/beauty retailers (Hasaki, Pharmacity) expose structured public APIs. Scraped prices can also contain bundle artifacts or 10x–100x outliers.

## Decision
1. **Hybrid Scraper Strategy (`backend/app/scraper/scraper_engine.py`):**
   - **Direct Public API:** Used for `Hasaki` and `Pharmacity` (zero scrape cost, high reliability).
   - **Apify / Playwright + Deterministic Fallback:** Used for `Shopee`, `Lazada`, `TikTok Shop`, and `GrabMart`, falling back to cached/mock snapshots if live extraction is blocked or times out (`REQUEST_TIMEOUT=15s`, `MAX_RETRIES=3`).
2. **Statistical Anomaly Filter (`backend/app/services/data_quality.py`):**
   - Observations exhibiting a `>50%` price jump/drop relative to baseline (`is_suspicious=True`) are quarantined from automated CPI calculations and repricing triggers.

## Consequences
- Resilient demo and production execution even when marketplace anti-bot gates trigger.
- Prevents outlier scrapes from triggering false severe-undercut alerts or margin-destroying price drops.

