# PITCH PART 2 - TECHNICAL PIPELINE

## 1. Kien truc Tong quan (System Overview)

Backend thuc te dang chay bang **FastAPI** va mount router tai `backend/app/main.py`, gom cac nhom API `products`, `pricing`, `alerts`, `scraper`, `agent`, `sync` tai [backend/app/main.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/main.py:49). Frontend theo README dang chay bang **React + Vite** tren port `3000`, con backend la `8001` theo [README.md](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/README.md) va [backend/app/main.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/main.py:36).

Lop du lieu dung **SQLite theo mac dinh** neu `USE_SQLITE=True`, ghi vao file `backend/guardian.db`; neu tat co nay thi chuyen sang **PostgreSQL** qua `DATABASE_URL` / `DB_URL` hoac bo bien split host-port-user-password-name tai [backend/app/config.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/config.py:18). Session SQLAlchemy duoc khoi tao trong [backend/app/db/session.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/db/session.py:5), va schema duoc tao tu dong bang `Base.metadata.create_all(bind=engine)` khi app boot tai [backend/app/main.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/main.py:10).

Luong du lieu hien tai la **hybrid sync + async**:

- Request CRUD/import thong thuong chay dong bo qua FastAPI route.
- Scraper tung SKU / all SKU dung wrapper sync `scrape_realtime_competitor_prices()` nhung ben trong goi async engine va `asyncio.gather()` de fetch nhieu kenh song song tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:551).
- Agent loop khong dung queue worker ngoai he thong; no chay nen qua `BackgroundTasks`, `threading.Lock` va scheduler thread in-process tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:26), [backend/app/services/agent_runtime.py](/F:/JOB/GenAI%20Fund%20-%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/agent_runtime.py:12) va [backend/app/services/daily_scheduler.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/daily_scheduler.py:8).

## 2. Duong ong xu ly du lieu (Data Cleaning & Mapping)

### 2.1 Barcode SSOT va giu so 0 dau

Barcode dang duoc coi la khoa nghiep vu duy nhat o 3 tang:

- Pydantic schema dat `barcode: str` trong `ProductBase` tai [backend/app/schemas.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/schemas.py:52).
- SQLAlchemy model luu `Product.barcode` bang `String(50)`, `unique=True`, `nullable=False` tai [backend/app/db/models.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/db/models.py:8).
- Importer khong ep barcode sang so; `_pick_first()` luon chuyen moi gia tri ve `str(value).strip()` truoc khi tra ve tai [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:139).

Dieu nay giu duoc so `0` dau trong cac file CSV vi `csv.DictReader` doc san thanh chuoi tai [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:108). Tuy nhien, code hien tai **khong co validator EAN-13 checksum**, cung **khong co zero-padding de phuc hoi** neu upstream da gui JSON barcode dang so va mat `0` truoc khi vao he thong. Noi cach khac, he thong bao ve barcode theo huong **luu dang chuoi va khong ep sang numeric**, chu khong phuc hoi du lieu da hong.

### 2.2 Regex cleansing va parse gia tho

Importer dung `_parse_price()` de lam sach gia tri gia:

- chi giu ky tu so, dau `.` va `,`
- nhan dien separator cuoi co 1-2 chu so thap phan thi doi ve dang decimal
- neu separator khong phai decimal thi loai bo het, coi la thousands separator
- cuoi cung `float(cleaned)` truoc khi luu vao DB

Toan bo logic nam tai [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:151).

Ngoai importer, lop scrape con co 2 bo cleansing khac:

- `map_marketplace_result()._to_float()` lam sach cac truong gia tu payload marketplace tai [backend/app/services/platform_mappers.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/platform_mappers.py:49).
- `_parse_vnd()` trong scraper engine dung regex `\d{1,3}(?:[.,]\d{3})+` de rut gia VND khoi HTML text tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:208).

### 2.3 Mapping cot upload va tao competitor link

Importer nhan nhieu alias cot nguon nhu `barcode`, `ean`, `sku_code`, `ma_san_pham`; `guardian_price`, `selling_price`, `gia_ban`; `cost_price`, `gia_von` trong `FIELD_ALIASES` tai [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:10).

Endpoint ingest thuc te la:

- `POST /api/v1/products/import-csv`
- `POST /api/v1/products/import-dataset`

duoc khai bao tai [backend/app/routes/products.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/products.py:96).

`import_dataset_from_upload()` thuc hien:

1. `_load_records()` doc CSV/JSON
2. `_normalize_record()` map alias, parse gia, default `cost_price`, `image_url`, `description`
3. validate barcode, name, category, guardian_price, duplicate barcode
4. `_reset_operational_tables()` de clear bang van hanh cu
5. tao `Product`
6. tao `CompetitorLink` neu file dau vao co san URL doi thu

Logic nay nam tai [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:29).

### 2.4 "Fuzzy Mapping" trong code hien tai thuc su la gi

Codebase hien tai **khong co mot service fuzzy matching chuyen biet de tim link doi thu**. Link discovery that su chi tao search URL tu `product.name or product.barcode` qua `_slugify_query()` va `SEARCH_URL_TEMPLATES` tai [backend/app/services/link_discovery.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/link_discovery.py:8).

Co 2 diem "fuzzy-like" dang ton tai, nhung o tang khac:

- Trong scraper runtime, `_match_score()` dung `difflib.SequenceMatcher`, token overlap, penalty cho combo/gift set va sanity-check theo gia de chon candidate scrape phu hop nhat trong [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:96).
- Trong sample UAT viewer, `_best_catalog_match()` dung token overlap de match title tu JSON sample voi catalog noi bo tai [backend/app/services/scraped_samples.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/scraped_samples.py:20).

Vi vay, neu can noi chinh xac trong Demo Day: **link discovery hien la search-driven bootstrap, con fuzzy matching hien dien o lop chon candidate scrape va sample matching, chua phai mot catalog matcher production-grade.**

## 3. Chien luoc Scraper & La chan cuu sinh (Scraper & Demo Fallback)

### 3.1 Hien trang "Scraper Factory Pattern"

Sau khi quet `backend/app/scraper/`, backend hien tai **khong co**:

- class `BaseScraper`
- class `ScraperFactory`
- thu muc `strategies/`

Thu muc scraper thuc te chi co `scraper_engine.py` va `mock_scraper.py`. Nghia la he thong hien tai dang dung **function-oriented orchestrator**, khong phai factory pattern class-based.

Thay vao do, `scraper_engine.py` dong vai tro bo dinh tuyen trung tam, gom cac chien luoc channel-specific:

- `scrape_via_apify()` cho Shopee/Lazada
- `scrape_via_brightdata()` cho Hasaki
- `scrape_via_playwright()` cho Hasaki
- `scrape_via_pharmacity_api()` cho Pharmacity
- `scrape_via_crawl4ai()` cho Pharmacity
- `simulate_competitor_price()` lam fallback cuoi

Tat ca duoc dieu phoi boi `_fetch_competitor_price()` tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:519).

### 3.2 Doi thu nao da co chien luoc scrape thuc te

Trong engine hien tai, cac kenh co nhanh thuc thi thuc su la:

- `Shopee`: Apify actor `xtracto/shopee-scraper` qua `scrape_via_apify()`
- `Lazada`: Apify actor `abotapi/lazada-scraper` qua `scrape_via_apify()`
- `Hasaki`: Bright Data truoc, neu khong duoc thi Playwright
- `Pharmacity`: goi public JSON API truoc, neu khong duoc thi Crawl4AI

`TikTok Shop` co nhac trong comment cua `APIFY_ACTORS` va trong mot nhanh selector Playwright cu, nhung **khong nam trong `COMPETITORS` runtime hien tai**, va cung **khong duoc wire thanh mot nhanh scrape song song thuc thi** trong `_fetch_competitor_price()` tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:14) va [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:519).

### 3.3 Defensive execution khi mat mang, bi chan IP, thieu token

Lop phong thu demo duoc viet kha ro theo chuoi "try real -> return None -> chuyen kenh / chuyen fallback":

- `apify_enabled()` chi mo scrape Apify khi `APIFY_ENABLED=true`; neu tat co nay, thieu token, hoac kenh chua duoc wire, ham tra `None` ngay tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:143).
- `scrape_via_apify()` co retry 1 lan va bat exception, chi `print()` loi roi tra `None` de engine xuong nhanh sau tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:145).
- `scrape_via_brightdata()` chi chay khi co `BRIGHT_DATA_KEY`/`BRIGHTDATA_API_TOKEN` va `BRIGHTDATA_ZONE`; neu thieu bien moi truong hoac parse that bai thi retry 1 lan roi `return None` tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:214).
- `scrape_via_pharmacity_api()`, `scrape_via_crawl4ai()`, `scrape_via_playwright()` deu theo mau bat exception -> `print()` -> `return None`.
- `_fetch_competitor_price()` luon co buoc 4: neu tat ca nhanh real fail thi goi `simulate_competitor_price()` de moi channel van tra ve gia so sanh duoc tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:547).
- Trong `scrape_competitor_prices_for_product_async()`, neu mot coroutine channel tra exception thi van khong lam chet ca SKU; engine doi channel do sang simulator tai [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:571).

Noi ngan gon: **la chan cuu sinh runtime thuc su la simulator deterministic**, khong phai file fixture JSON.

### 3.4 Co che fallback JSON co ton tai khong, va kich hoat khi nao

Neu chi noi dung 100% theo code:

- Backend **khong co** bien `APIFY_FALLBACK_TO_FIXTURE`.
- Backend **khong co** nhanh nao trong `scraper_engine.py` tu dong doc `backend/data/*.json` de thay the ket qua scrape live.
- Co che doc JSON offline hien co nam trong `load_branch_scrape_samples()` tai [backend/app/services/scraped_samples.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/scraped_samples.py:45), nhung file duoc doc la **2 file root-level**:
  - `dataset_shopee-scraper_2026-07-06_05-01-14-978.json`
  - `dataset_shopee-scraper_2026-07-06_04-32-31-501.json`
- Nhanh nay chi duoc expose qua endpoint `GET /api/v1/scraper/branch-samples` tai [backend/app/routes/scraper.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/scraper.py:91).

Vi vay, dieu kien kich hoat JSON sample hien tai la: **nguoi dung/goi frontend truy cap endpoint branch-samples**. No dung de trinh dien bang chung scrape UAT, **khong phai** fallback tu dong de cuu `trigger scrape` live.

## 4. Luong Tinh tien 6 tang (End-to-End Pipeline)

Pipeline `Ingest -> Discover -> Scrape -> Analyze -> Decide -> Approve` dang map vao code nhu sau:

### 4.1 Ingest

- Endpoint: `POST /api/v1/products/import-csv`, `POST /api/v1/products/import-dataset`
- Route: `import_products_csv()` / `import_products_dataset()`
- Service chinh: `import_dataset_from_upload()`

Tham chieu: [backend/app/routes/products.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/products.py:96), [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:29).

### 4.2 Discover

- Service chinh: `ensure_competitor_link()`
- Co che: tao hoac lay `CompetitorLink` tu `SEARCH_URL_TEMPLATES`
- Phat dong boi scraper runtime va sync route

Tham chieu: [backend/app/services/link_discovery.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/link_discovery.py:17), [backend/app/routes/sync.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/sync.py:23), [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:563).

### 4.3 Scrape

- Single SKU: `scrape_realtime_competitor_prices()`
- Multi SKU: `run_scraper_for_all_products()`
- API trigger: `POST /api/v1/scraper/trigger`
- API sync theo barcode: `POST /api/sync-price/{barcode}`

Tham chieu: [backend/app/routes/scraper.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/scraper.py:44), [backend/app/routes/sync.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/sync.py:19), [backend/app/scraper/scraper_engine.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/scraper/scraper_engine.py:612).

### 4.4 Analyze

- CPI product-level: `calculate_cpi_for_product()`
- CPI all products: `calculate_all_cpi()`
- Channel-level intelligence: `build_channel_intelligence()`
- Route phuc vu UI: `GET /api/v1/pricing/channel-index`, `GET /api/v1/pricing/cpi-index`, `GET /api/v1/pricing/overview`

Tham chieu: [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:6), [backend/app/services/channel_intelligence.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/channel_intelligence.py:51), [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:61).

### 4.5 Decide

- Queue task: `create_agent_task()`
- Runtime: `run_agent_task()`
- Agent loop: `run_agentic_optimization_loop()`
- Build decision context: `build_alert_decision_contexts()`
- Margin decision: `run_margin_guardian_for_alert()`

Tham chieu: [backend/app/services/agent_runtime.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/agent_runtime.py:41), [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:13), [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:126).

### 4.6 Approve

- Endpoint approve: `POST /api/v1/agent/actions/{action_id}/approve`
- Endpoint reject: `POST /api/v1/agent/actions/{action_id}/reject`
- Khi approve `AUTO_PRICE_MATCH`, code cap nhat `Product.guardian_price`, resolve alerts, recalculate CPI

Tham chieu: [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:158).

## 5. Ket luan ky thuat de dung tren Demo Day

Kien truc backend hien tai rat hop de demo vi no co 3 lop bao hiem ro rang:

- **SSOT barcode dang chuoi** de tranh vo ma SKU/EAN khi ingest.
- **Search-driven discovery + candidate scoring** de khong phu thuoc vao link doi thu cap san.
- **Hybrid scraper voi simulator fallback** de du scraper live that bai vi token, mang, render JS hay bot protection, pipeline van sinh ra `CompetitorPrice`, CPI, alert va agent action.

Tuy nhien, neu can noi that va chinh xac truoc judge:

- chua co `BaseScraper` / `ScraperFactory` / `strategies/`,
- chua co fixture JSON fallback tu dong trong runtime scrape,
- va "fuzzy mapping" hien tai la cac heuristic cuc bo, chua phai mot matching engine trung tam.
