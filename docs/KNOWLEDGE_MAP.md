# Bản đồ Tri thức & Kiến trúc Sống động (`Living Knowledge Map`)
## Dự án: `guardian-pricing-os` (`AABW26-RHP3`)

> **Tài liệu điều hướng trung tâm:** Thiết kế theo nguyên lý **Top-Down Progressive Disclosure** (Tổng quan $\rightarrow$ Chi tiết $\rightarrow$ Thuật toán & Safety Guardrails), đồng bộ 100% với mã nguồn thực tế trong repository.

---

## Phần 1: Mạng lưới Kiến trúc Tương tác (`Interactive Neural Knowledge Graph`)

Nhấp trực tiếp vào từng khối (node) trên sơ đồ bên dưới để mở tệp mã nguồn hoặc cấu hình tương ứng trên GitHub:

```mermaid
flowchart LR
    CFG["Configs & Rules<br/>(configs/pricing_rules.yaml)"]
    ING["Ingestion & Mappers<br/>(data_ingestion.py)"]
    SCR["Hybrid Scraper<br/>(scraper_engine.py)"]
    DQ["Anomaly Filter >50%<br/>(data_quality.py)"]
    DB["SQLAlchemy ORM<br/>(models.py)"]
    CPI["CPI & Alert Engine<br/>(cpi_calculator.py)"]
    ORCH["Orchestrator<br/>(agent_orchestrator.py)"]
    MG["Margin Guardian<br/>(margin_guardian_agent.py)"]
    SN["Supplier Negotiator<br/>(supplier_negotiator_agent.py)"]
    HITL["HITL API Gate<br/>(routes/agent.py)"]
    LF["Langfuse Tracing<br/>(runtime_support.py)"]
    UI["Mission Control UI<br/>(AgentWorkspace.jsx)"]
    BI["Power BI Star Schema<br/>(powerbi/README.md)"]

    CFG --> CPI
    CFG --> MG
    ING --> SCR
    SCR --> DQ
    DQ --> DB
    DB --> CPI
    CPI --> ORCH
    ORCH --> MG
    MG -- "margin >= min_margin" --> HITL
    MG -- "margin < min_margin" --> SN
    SN --> HITL
    ORCH -. "spans" .-> LF
    HITL <--> UI
    DB --> BI

    click CFG "../configs/pricing_rules.yaml" "Mở configs/pricing_rules.yaml"
    click ING "../backend/app/services/data_ingestion.py" "Mở data_ingestion.py"
    click SCR "../backend/app/scraper/scraper_engine.py" "Mở scraper_engine.py"
    click DQ "../backend/app/services/data_quality.py" "Mở data_quality.py"
    click DB "../backend/app/db/models.py" "Mở models.py"
    click CPI "../backend/app/services/cpi_calculator.py" "Mở cpi_calculator.py"
    click ORCH "../backend/app/agents/orchestrator/agent_orchestrator.py" "Mở agent_orchestrator.py"
    click MG "../backend/app/agents/margin_guardian/margin_guardian_agent.py" "Mở margin_guardian_agent.py"
    click SN "../backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py" "Mở supplier_negotiator_agent.py"
    click HITL "../backend/app/routes/agent.py" "Mở routes/agent.py"
    click LF "../backend/app/agents/shared/runtime_support.py" "Mở runtime_support.py"
    click UI "../frontend/src/pages/AgentWorkspace.jsx" "Mở AgentWorkspace.jsx"
    click BI "../powerbi/README.md" "Mở powerbi/README.md"
```

---

## Phần 2: Lộ trình Đọc hiểu trong 15 Phút (`15-Minute Onboarding Path`)

| Thứ tự | Thời lượng | Tệp cần đọc | Mục tiêu nắm bắt |
|---|---|---|---|
| **1** | 2 phút | [backend/app/main.py](../backend/app/main.py) | Cách FastAPI khởi tạo DB, CORS/GZip, gắn 6 routers `/api/v1/*` và lifecycle hooks. |
| **2** | 2 phút | [backend/app/db/models.py](../backend/app/db/models.py) | 7 bảng cốt lõi (`products`, `competitor_prices`, `competitor_links`, `pricing_indices`, `alerts`, `agent_tasks`, `agent_actions`). |
| **3** | 3 phút | [cpi_calculator.py](../backend/app/services/cpi_calculator.py) & [data_quality.py](../backend/app/services/data_quality.py) | Công thức CPI, ngưỡng `±10%`, undercut `>20%`, bộ lọc bất thường `>50%` và SLA `24h`. |
| **4** | 4 phút | [agent_orchestrator.py](../backend/app/agents/orchestrator/agent_orchestrator.py) & [margin_guardian_agent.py](../backend/app/agents/margin_guardian/margin_guardian_agent.py) | Vòng lặp `Perceive → Reason → Act`, rẽ nhánh `AUTO_PRICE_MATCH` vs `SUPPLIER_EMAIL_DRAFT`. |
| **5** | 2 phút | [backend/app/routes/agent.py](../backend/app/routes/agent.py) | Máy trạng thái HITL (`Pending` → `Approved` / `Rejected`) và cập nhật giá hệ thống. |
| **6** | 2 phút | [frontend/src/pages/AgentWorkspace.jsx](../frontend/src/pages/AgentWorkspace.jsx) | Giao diện vận hành Mission Control, live agent status và hàng đợi phê duyệt. |

---

## Phần 3: Cây Tri thức Mở rộng 3 Cấp (`7 Architectural Layers`)

<details>
<summary><strong>Tầng 1: Governance, Cấu hình & Hợp đồng Dữ liệu (<code>.agent/</code>, <code>configs/</code>, <code>config.py</code>, <code>schemas.py</code>)</strong></summary>

<details>
<summary><code>backend/app/config.py</code> — Quản lý Settings, DB URI & Bảng giá Scrape</summary>

1. **Vai trò & Vị trí:** Nạp biến môi trường (`.env`), chọn SQLite WAL hoặc PostgreSQL SSL, đọc/ghi `backend/data/config.json`.
2. **Logic cốt lõi:** `Settings` (`BaseSettings`), `get_agent_config()`, `save_agent_config()`, `get_scrape_cost_for()`.
3. **Hợp đồng dữ liệu:** Output `sqlalchemy_database_uri: str`, `dict` cấu hình agent (`underprice_threshold`, `overprice_threshold`, `min_margin`, `custom_instruction`).
4. **Tham số cấu hình:** `ALERT_UNDERPRICE_THRESHOLD = 0.10`, `ALERT_OVERPRICE_THRESHOLD = 0.10`, `PRICING_TARGET_SKU_COUNT = 200`, `PRICING_FRESHNESS_HOURS = 24`, `DEFAULT_SCRAPE_COST_PER_PLATFORM` (`Hasaki`/`Pharmacity`: `0.0`, `Shopee`/`Lazada`: `300.0`, `TikTok Shop`: `350.0`, `GrabMart`: `250.0`).
5. **Lý do thiết kế & Ngoại lệ:** Tự động chuyển `postgres://` sang `postgresql://` và gắn `sslmode=require`; làm sạch comment `#` inline trong chuỗi float env.
6. **Liên kết chéo:** [config.py](../backend/app/config.py) | [pricing_rules.yaml](../configs/pricing_rules.yaml) | [DEPLOYMENT_AND_QA.md](DEPLOYMENT_AND_QA.md)

</details>

<details>
<summary><code>backend/app/schemas.py</code> — Hợp đồng Pydantic v2 cho toàn bộ REST API</summary>

1. **Vai trò & Vị trí:** Định nghĩa schema validate dữ liệu vào/ra giữa FastAPI và React Frontend.
2. **Logic cốt lõi:** `Product`, `ProductDetail`, `CompetitorPrice`, `PricingIndex`, `Alert`, `OverviewStats`, `ChannelIntelligence`, `AgentTask`, `AgentAction`, `AgentConfig`, `AgentBriefingSummary`.
3. **Hợp đồng dữ liệu:** `barcode: str` (bắt buộc string), `ConfigDict(from_attributes=True)` để serialize trực tiếp từ SQLAlchemy ORM.
4. **Tham số cấu hình:** Mặc định `stock_status = "IN_STOCK"`, `is_suspicious = False`, `status = "Pending"`.
5. **Lý do thiết kế & Ngoại lệ:** Tách `ProductCreate` / `ProductUpdate` (partial optional fields) khỏi `ProductDetail` để tránh lộ hoặc ghi đè ngoài ý muốn các quan hệ con.
6. **Liên kết chéo:** [schemas.py](../backend/app/schemas.py) | [API_AND_CODEBASE_GUIDE.md](API_AND_CODEBASE_GUIDE.md)

</details>

<details>
<summary><code>configs/pricing_rules.yaml</code>, <code>configs/channels.yaml</code> & <code>.agent/</code> — Quy tắc tập trung & ADR</summary>

1. **Vai trò & Vị trí:** Chuẩn hóa ngưỡng định giá (`configs/pricing_rules.yaml`), danh sách 6 kênh (`configs/channels.yaml`), ADRs (`ADR-001`, `ADR-002`), coding standards và system spec (`AABW26_RHP3_SYSTEM_SPEC.md`).
2. **Logic cốt lõi:** Ghi nhận kiến trúc Hybrid Multi-Agent (`ADR-001`) và Defensive Hybrid Scraping (`ADR-002`).
3. **Hợp đồng dữ liệu:** YAML declarative specs & Markdown governance capsules.
4. **Tham số cấu hình:** `cpi_underprice_threshold: 0.10`, `severe_undercut_threshold: 0.20`, `anomaly_price_jump_threshold: 0.50`, `default_min_gross_margin: 0.15`.
5. **Lý do thiết kế & Ngoại lệ:** Tách biệt rule tài chính & quyết định kiến trúc khỏi prompt LLM để AI coding assistants và kỹ sư tuân thủ cùng một nguồn chuẩn.
6. **Liên kết chéo:** [pricing_rules.yaml](../configs/pricing_rules.yaml) | [channels.yaml](../configs/channels.yaml) | [ADR-001](../.agent/architecture/ADR-001-hybrid-agentic-pricing.md) | [ADR-002](../.agent/architecture/ADR-002-defensive-scraping.md) | [PYTHON_AND_REACT_STANDARDS.md](../.agent/coding_standards/PYTHON_AND_REACT_STANDARDS.md)

</details>

</details>

<details>
<summary><strong>Tầng 2: Lưu trữ & Vòng đời Dữ liệu (<code>backend/app/db/</code>, <code>data/processed/</code>, <code>data/metadata/</code>)</strong></summary>

<details>
<summary><code>backend/app/db/models.py</code> & <code>session.py</code> — Lược đồ 7 Bảng & Engine SQLite/PostgreSQL</summary>

1. **Vai trò & Vị trí:** Tầng Persistence trung tâm của `guardian-pricing-os`.
2. **Logic cốt lõi:** 7 ORM models: `Product` (`products`), `CompetitorPrice` (`competitor_prices`), `CompetitorLink` (`competitor_links`), `PricingIndex` (`pricing_indices`), `Alert` (`alerts`), `AgentTask` (`agent_tasks`), `AgentAction` (`agent_actions`).
3. **Hợp đồng dữ liệu:** `Product.barcode` kiểu `String(50)` (`unique=True`); `CompetitorPrice` lưu `raw_price`, `discount`, `net_price`, `is_suspicious`, `scrape_cost`.
4. **Tham số cấu hình:** `pool_size=5`, `max_overflow=5`, `pool_recycle=1800`; SQLite pragmas: `PRAGMA journal_mode=WAL;`, `synchronous=NORMAL`, `cache_size=-64000`.
5. **Lý do thiết kế & Ngoại lệ:** Bật `cascade="all, delete-orphan"` trên `Product` để khi import catalog mới không để lại bản ghi mồ côi.
6. **Liên kết chéo:** [models.py](../backend/app/db/models.py) | [session.py](../backend/app/db/session.py) | [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md)

</details>

<details>
<summary><code>backend/app/services/demo_seed.py</code> & <code>startup_bootstrap.py</code> — Nạp Catalog 200 SKUs & 6 Kênh</summary>

1. **Vai trò & Vị trí:** Tự động khởi tạo dữ liệu mẫu khi DB trống ở môi trường local/demo và phục vụ endpoint `POST /api/v1/products/seed-demo`.
2. **Logic cốt lõi:** `seed_demo_dataset()` đọc `data/processed/sku_master.csv` (200 SKUs) và `data/processed/competitor_mock.csv` (8,400 dòng lịch sử), tạo `1,200` `CompetitorLink`, rồi gọi `calculate_all_cpi()`.
3. **Hợp đồng dữ liệu:** Input từ `data/processed/*.csv` (đọc bằng `csv.DictReader` giữ nguyên chuỗi barcode); Output `dict` thống kê số lượng products/prices/links đã seed.
4. **Tham số cấu hình:** `DEMO_ENVIRONMENTS = {"development", "demo", "local", "test"}`, `AUTO_SEED_DEMO = True`.
5. **Lý do thiết kế & Ngoại lệ:** `ensure_startup_catalog()` tự động vô hiệu hóa ở `production` hoặc khi `existing_products > 0` để không ghi đè dữ liệu thật.
6. **Liên kết chéo:** [demo_seed.py](../backend/app/services/demo_seed.py) | [startup_bootstrap.py](../backend/app/services/startup_bootstrap.py) | [test_demo_seed.py](../backend/tests/integration/test_demo_seed.py) | [test_startup_bootstrap.py](../backend/tests/unit/test_startup_bootstrap.py)

</details>

<details>
<summary><code>data/processed/</code> & <code>data/metadata/channel_inventory.csv</code> — Dữ liệu Chuẩn hóa & Độ phủ Kênh</summary>

1. **Vai trò & Vị trí:** Lưu trữ bộ dữ liệu chuẩn hóa phục vụ demo, kiểm thử và Power BI.
2. **Logic cốt lõi:** `sku_master.csv` (200 SKUs), `competitor_mock.csv` (8,400 bản ghi qua 7 snapshots), `five_sku_dataset.json`, `channel_inventory.csv` (tổng hợp 6 kênh × 200 SKUs = 1,200 links).
3. **Hợp đồng dữ liệu:** Cột `barcode` giữ nguyên định dạng chuỗi EAN-13; `competitor_mock.csv` gồm 11 cột chuẩn.
4. **Tham số cấu hình:** 6 kênh (`Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki`, `Pharmacity`), `1,400` dòng/kênh.
5. **Lý do thiết kế & Ngoại lệ:** Tách biệt `data/raw/` (JSON scrape thô bất biến) khỏi `data/processed/` để đảm bảo tái lập dữ liệu sạch.
6. **Liên kết chéo:** [channel_inventory.csv](../data/metadata/channel_inventory.csv) | [sku_master.csv](../data/processed/sku_master.csv)

</details>

</details>

<details>
<summary><strong>Tầng 3: Thu thập Đa kênh & Phòng vệ (<code>data_ingestion.py</code>, <code>platform_mappers.py</code>, <code>link_discovery.py</code>, <code>scraper/</code>)</strong></summary>

<details>
<summary><code>backend/app/services/data_ingestion.py</code> & <code>platform_mappers.py</code> — Ingestion & Bóc tách Net Price</summary>

1. **Vai trò & Vị trí:** Tiếp nhận file CSV/JSON upload từ người dùng và chuẩn hóa payload đa sàn về schema nội bộ.
2. **Logic cốt lõi:**
   - `Net Price` (`platform_mappers.py`): $$\text{Net Price} = \max(\text{Sale Price} - \text{Voucher Amount}, 0)$$
   - Regex trích xuất voucher: `(\d+(?:[.,]\d+)?)\s*k\b` (VD: `"30k"` $\rightarrow$ `30,000.0`).
   - Chia đơn giá combo: `bundle_price / bundle_quantity`.
3. **Hợp đồng dữ liệu:** Input `bytes` (CSV/JSON) hoặc `payload: Dict`; Output `Product`, `CompetitorLink` và dict chuẩn hóa (`raw_price`, `net_price`, `discount`, `stock_status`).
4. **Tham số cấu hình:** `FIELD_ALIASES`, `PLATFORM_URL_FIELDS` cho 6 sàn TMĐT.
5. **Lý do thiết kế & Ngoại lệ:** Nếu file upload không có dòng hợp lệ nào (`not valid_rows`), hàm raise `ValueError` trước khi gọi `_reset_operational_tables(db)` để **bảo toàn nguyên vẹn catalog hiện có**.
6. **Liên kết chéo:** [data_ingestion.py](../backend/app/services/data_ingestion.py) | [platform_mappers.py](../backend/app/services/platform_mappers.py) | [test_ingestion_and_mapping.py](../backend/tests/unit/test_ingestion_and_mapping.py)

</details>

<details>
<summary><code>backend/app/services/link_discovery.py</code> & <code>scraper/scraper_engine.py</code> — Hybrid Scraping & Fallback</summary>

1. **Vai trò & Vị trí:** Tự động tìm link sản phẩm (`ensure_competitor_link`) và cào giá đa kênh với cơ chế phòng vệ (`ADR-002`).
2. **Logic cốt lõi:** Ưu tiên Public JSON API (`Hasaki`, `Pharmacity`), sau đó `Apify` (`scrape_via_apify`), `BrightData` / `Playwright`, và fallback xác định về `simulate_competitor_price` trong `scraper_engine.py`.
3. **Hợp đồng dữ liệu:** Input `Product` + `CompetitorLink`; Output bản ghi `CompetitorPrice` kèm `scrape_cost` (VND).
4. **Tham số cấu hình:** `REQUEST_TIMEOUT = 15`, `MAX_RETRIES = 3`, `apify_enabled()`.
5. **Lý do thiết kế & Ngoại lệ:** Đảm bảo pipeline không bao giờ gãy khi sàn TMĐT bật anti-bot hoặc thiếu API key ngoài môi trường production.
6. **Liên kết chéo:** [link_discovery.py](../backend/app/services/link_discovery.py) | [scraper_engine.py](../backend/app/scraper/scraper_engine.py) | [scraped_samples.py](../backend/app/services/scraped_samples.py)

</details>

</details>

<details>
<summary><strong>Tầng 4: Động cơ Định lượng CPI & Lọc Bất thường (<code>data_quality.py</code>, <code>channel_intelligence.py</code>, <code>cpi_calculator.py</code>, <code>business_kpis.py</code>)</strong></summary>

<details>
<summary><code>backend/app/services/data_quality.py</code> — Chấm điểm Chất lượng Dữ liệu & SLA 24h</summary>

1. **Vai trò & Vị trí:** Đánh giá độ tin cậy bằng chứng thị trường cho từng SKU trước khi Agent ra quyết định.
2. **Logic cốt lõi:**
   $$\text{Data Quality (\%)} = 0.35 \cdot \text{Coverage\%} + 0.30 \cdot \text{Validity\%} + 0.25 \cdot \text{Freshness\%} + 0.10 \cdot \text{LinkCoverage\%}$$
   Phân loại `confidence_label`: `High` ($\ge 80\%$), `Medium` ($\ge 60\%$), `Low` ($< 60\%$).
3. **Hợp đồng dữ liệu:** Input `db: Session, product: Product`; Output `Dict` gồm `data_quality_pct`, `confidence_label`, `data_quality_reasons`.
4. **Tham số cấu hình:** `settings.PRICING_FRESHNESS_HOURS = 24`.
5. **Lý do thiết kế & Ngoại lệ:** Loại bỏ các quan sát `OUT_OF_STOCK`, `is_suspicious=True`, hoặc `net_price <= 0` khỏi tập `valid_observations`.
6. **Liên kết chéo:** [data_quality.py](../backend/app/services/data_quality.py) | [test_business_kpis.py](../backend/tests/unit/test_business_kpis.py)

</details>

<details>
<summary><code>backend/app/services/cpi_calculator.py</code> & <code>channel_intelligence.py</code> — Động cơ CPI & Lọc Nhảy giá &gt;50%</summary>

1. **Vai trò & Vị trí:** Tính chỉ số cạnh tranh giá (CPI), tổng hợp hiệu năng từng kênh và sinh `Alert`.
2. **Logic cốt lõi:**
   - **CPI:** $$\text{CPI} = \left(\frac{\text{guardian\_price}}{\text{avg\_competitor\_net\_price}}\right) \times 100$$
   - **Lọc bất thường (`check_price_anomaly`):** So sánh `new_net_price` với trung bình `10` giá lịch sử sạch gần nhất; lệch **`> 50%`** gắn cờ `is_suspicious = True`.
   - **Tỷ lệ phá giá (`cheaper_ratio`):** $$\text{cheaper\_ratio} = \frac{\text{guardian\_price} - \text{net\_price}}{\text{guardian\_price}}$$
3. **Hợp đồng dữ liệu:** Cập nhật bảng `pricing_indices` và tạo mới `alerts` chưa xử lý (`Overpriced`, `Underpriced`, `Competitor Undercutting`).
4. **Tham số cấu hình:** `overprice_threshold = 0.10` (`CPI > 110`), `underprice_threshold = 0.10` (`CPI < 90`), severe undercut **`> 0.20`** (`severity = "High"`).
5. **Lý do thiết kế & Ngoại lệ:** Sử dụng `func.row_number().over(partition_by=(product_id, competitor_name))` để lấy đúng 1 quan sát mới nhất trên mỗi kênh, tránh thiên lệch do số lần cào không đều.
6. **Liên kết chéo:** [cpi_calculator.py](../backend/app/services/cpi_calculator.py) | [channel_intelligence.py](../backend/app/services/channel_intelligence.py) | [test_channel_intelligence.py](../backend/tests/unit/test_channel_intelligence.py)

</details>

<details>
<summary><code>backend/app/services/business_kpis.py</code> — Scorecard KPIs Thương mại</summary>

1. **Vai trò & Vị trí:** Tổng hợp chỉ số rủi ro biên lợi nhuận (`estimated_margin_exposure_vnd`), cơ hội khớp giá (`alignment_opportunity_vnd`) và tỷ lệ chấp thuận HITL (`recommendation_acceptance_pct`).
2. **Logic cốt lõi:** `build_business_kpis(db)` xếp hạng quyết định theo độ ưu tiên `(severity_rank, -abs(price_gap_pct), margin_if_matched_pct)`.
3. **Hợp đồng dữ liệu:** Output JSON dict phục vụ `GET /api/v1/agent/kpis`.
4. **Tham số cấu hình:** Phụ thuộc trạng thái `AgentAction` (`Pending`, `Approved`, `Rejected`, `Executed`) và `AgentTask`.
5. **Lý do thiết kế & Ngoại lệ:** Xử lý an toàn timezone-naive/aware cho `_duration_seconds` và chia cho `0` trong `_percentage`.
6. **Liên kết chéo:** [business_kpis.py](../backend/app/services/business_kpis.py) | [test_business_kpis.py](../backend/tests/unit/test_business_kpis.py)

</details>

</details>

<details>
<summary><strong>Tầng 5: Điều phối Multi-Agent & Chốt chặn Biên lợi nhuận (<code>agents/</code>, <code>runtime_support.py</code>, <code>agent_runtime.py</code>)</strong></summary>

<details>
<summary><code>backend/app/agents/orchestrator/agent_orchestrator.py</code> — Điều phối Chu trình 4 Pha</summary>

1. **Vai trò & Vị trí:** Nhạc trưởng điều phối chu trình `Perceive → Reason → Act → Verify` cho tối đa `max_alerts = 6` SKU mỗi lần chạy.
2. **Logic cốt lõi:** `run_agentic_optimization_loop()` gọi `MarketObserver` $\rightarrow$ `_select_priority_alerts()` $\rightarrow$ `run_margin_guardian_for_alert()` $\rightarrow$ ghi `AgentAction`.
3. **Hợp đồng dữ liệu:** Tạo/cập nhật `AgentTask` và sinh `AgentAction` (`status="Pending"`).
4. **Tham số cấu hình:** `refresh_market_data: bool = True`, `max_alerts: int = 6`.
5. **Lý do thiết kế & Ngoại lệ:** **Idempotency Guardrail** — kiểm tra nếu đã tồn tại `AgentAction` trạng thái `Pending` cho cùng `(product_id, action_type)` thì tái sử dụng, không tạo spam hàng đợi duyệt.
6. **Liên kết chéo:** [agent_orchestrator.py](../backend/app/agents/orchestrator/agent_orchestrator.py) | [test_live_runtime.py](../backend/tests/integration/test_live_runtime.py)

</details>

<details>
<summary><code>backend/app/agents/market_observer/market_observer_agent.py</code> & <code>market_observer_tools.py</code> — Thu thập & Chọn Giá Tham chiếu</summary>

1. **Vai trò & Vị trí:** Pha **Perceive** — lọc nhiễu giá đối thủ và dựng `decision_context` cho từng Alert.
2. **Logic cốt lõi:** `is_clean_price()` loại bỏ `OUT_OF_STOCK`, `is_suspicious`, `net_price <= 0`; `select_reference_price()` chọn giá đối thủ thấp nhất (hoặc giá gần nhất phía trên nếu `Underpriced`).
3. **Hợp đồng dữ liệu:** Input `Alert` + `CompetitorPrice`; Output `Dict` context cho `MarginGuardian` và `business_kpis.py`.
4. **Tham số cấu hình:** `min_margin` từ `get_agent_config()`.
5. **Lý do thiết kế & Ngoại lệ:** Hỗ trợ `build_alert_decision_contexts()` (batched) để giảm N+1 DB queries xuống còn 3 truy vấn.
6. **Liên kết chéo:** [market_observer_agent.py](../backend/app/agents/market_observer/market_observer_agent.py) | [market_observer_tools.py](../backend/app/agents/market_observer/market_observer_tools.py) | [test_agent_decisions.py](../backend/tests/unit/test_agent_decisions.py)

</details>

<details>
<summary><code>backend/app/agents/margin_guardian/margin_guardian_agent.py</code> & <code>margin_guardian_tools.py</code> — Chốt chặn Biên lợi nhuận</summary>

1. **Vai trò & Vị trí:** Pha **Reason** — tính toán tác động tài chính và quyết định chiến lược bảo vệ biên lợi nhuận.
2. **Logic cốt lõi:**
   $$\text{margin\_if\_matched\_pct} = \frac{\text{competitor\_price} - \text{cost\_price}}{\text{competitor\_price}} \times 100$$
   - Nếu `target_margin >= min_margin * 100` (`15.0%` mặc định): `strategy = "match"` $\rightarrow$ tạo `AUTO_PRICE_MATCH`.
   - Nếu `target_margin < min_margin * 100`: `strategy = "negotiate"` $\rightarrow$ chuyển giao `SupplierNegotiator`.
3. **Hợp đồng dữ liệu:** `AgentState` (`TypedDict`) chứa `cost_price`, `guardian_price`, `competitor_price`, `target_margin`, `strategy`, `actions_created`.
4. **Tham số cấu hình:** `cfg.get("min_margin", 0.15)`, `cfg.get("custom_instruction", "")`.
5. **Lý do thiết kế & Ngoại lệ:** Không bao giờ trực tiếp ghi đè `Product.guardian_price`; mọi đề xuất khớp giá đều đóng gói dưới dạng `Pending` `AgentAction`.
6. **Liên kết chéo:** [margin_guardian_agent.py](../backend/app/agents/margin_guardian/margin_guardian_agent.py) | [margin_guardian_tools.py](../backend/app/agents/margin_guardian/margin_guardian_tools.py) | [ADR-001](../.agent/architecture/ADR-001-hybrid-agentic-pricing.md)

</details>

<details>
<summary><code>backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py</code> & <code>tools.py</code> — Đàm phán Nhà cung cấp</summary>

1. **Vai trò & Vị trí:** Pha **Act** (nhánh bảo vệ biên lợi nhuận) — tra cứu chính sách hãng và soạn thảo email yêu cầu hỗ trợ giá vốn.
2. **Logic cốt lõi:** `lookup_supplier_policy()` đối chiếu `backend/data/knowledge/supplier_policies.txt` (La Roche-Posay / L'Oreal, Bioderma, Anessa / Shiseido, Durex / Reckitt); `generate_supplier_email()` sinh nội dung email kèm số liệu chênh lệch giá.
3. **Hợp đồng dữ liệu:** Output `AgentAction` loại `SUPPLIER_EMAIL_DRAFT` (`status="Pending"`).
4. **Tham số cấu hình:** Knowledge base tại `backend/data/knowledge/supplier_policies.txt`.
5. **Lý do thiết kế & Ngoại lệ:** Nếu chưa có policy riêng cho thương hiệu, `build_supplier_policy_template()` cung cấp mẫu điều khoản chuẩn để không gián đoạn luồng.
6. **Liên kết chéo:** [supplier_negotiator_agent.py](../backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py) | [supplier_negotiator_tools.py](../backend/app/agents/supplier_negotiator/supplier_negotiator_tools.py) | [supplier_policies.txt](../backend/data/knowledge/supplier_policies.txt)

</details>

<details>
<summary><code>backend/app/agents/shared/runtime_support.py</code> & <code>services/agent_runtime.py</code> — Langfuse Tracing & Live State</summary>

1. **Vai trò & Vị trí:** Quản lý trạng thái thực thi live (thread-safe với `_runtime_lock`), bọc tool calls (`run_agent_tool`) và tích hợp Langfuse SDK.
2. **Logic cốt lõi:** `get_langfuse_client()` chuẩn hóa `LANGFUSE_HOST` / `LANGFUSE_BASE_URL`, `set_active_agent()` ghi nhận handoff giữa 4 agents, `run_agent_task()` điều phối background execution.
3. **Hợp đồng dữ liệu:** Snapshot JSON cho `/api/v1/agent/runtime-status` (`active_agent`, `phase`, `recent_tools`, `agent_states`, `last_trace_url`).
4. **Tham số cấu hình:** `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`.
5. **Lý do thiết kế & Ngoại lệ:** Nếu thiếu credentials Langfuse, hệ thống tự động bỏ qua tracing mà không làm lỗi luồng agent chính.
6. **Liên kết chéo:** [runtime_support.py](../backend/app/agents/shared/runtime_support.py) | [agent_runtime.py](../backend/app/services/agent_runtime.py) | [test_live_runtime.py](../backend/tests/integration/test_live_runtime.py)

</details>

</details>

<details>
<summary><strong>Tầng 6: Giao tiếp REST API & Giao diện Điều hành Mission Control (<code>main.py</code>, <code>routes/*.py</code>, <code>frontend/src/</code>)</strong></summary>

<details>
<summary><code>backend/app/main.py</code> & <code>backend/app/routes/*.py</code> — FastAPI App & 6 Nhóm Endpoints</summary>

1. **Vai trò & Vị trí:** Cổng giao tiếp REST API (`/api/v1/*`, `/api/sync-price/{barcode}`) và vòng đời nền (`daily_scheduler`, `db_keepalive`).
2. **Logic cốt lõi:**
   - `agent.py`: `POST /run`, `POST /actions/{id}/approve` (cập nhật `Product.guardian_price` + tính lại CPI), `POST /actions/{id}/reject`.
   - `products.py`: CRUD + `POST /import-dataset`, `POST /seed-demo`.
   - `pricing.py`: `/overview`, `/channel-index`, `/visualization`, `/cpi-index`.
   - `alerts.py`, `scraper.py`, `sync.py`.
3. **Hợp đồng dữ liệu:** JSON qua Pydantic schemas; nén phản hồi lớn bằng `GZipMiddleware(minimum_size=1000)`.
4. **Tham số cấu hình:** `API_V1_STR = "/api/v1"`, CORS `allow_origins=["*"]`, cổng `:8001`.
5. **Lý do thiết kế & Ngoại lệ:** `_ensure_scrape_cost_column()` tự động migrate cột `scrape_cost` cho SQLite/PostgreSQL cũ khi khởi động.
6. **Liên kết chéo:** [main.py](../backend/app/main.py) | [agent.py](../backend/app/routes/agent.py) | [products.py](../backend/app/routes/products.py) | [pricing.py](../backend/app/routes/pricing.py) | [test_agent_actions.py](../backend/tests/integration/test_agent_actions.py) | [test_alert_routes.py](../backend/tests/integration/test_alert_routes.py) | [test_product_routes.py](../backend/tests/integration/test_product_routes.py)

</details>

<details>
<summary><code>frontend/src/App.jsx</code> & <code>frontend/src/pages/*.jsx</code> — 5 Màn hình Mission Control (React + Vite :3000)</summary>

1. **Vai trò & Vị trí:** Giao diện điều hành cho Category Manager theo dõi KPIs, CPI đa kênh, trạng thái Agent live và duyệt hành động HITL.
2. **Logic cốt lõi:** 5 trang lazy-loaded: `Overview.jsx` (Pricing Command), `ProductInsights.jsx` (SKU Insights & Import), `AgentWorkspace.jsx` (Live Agent Timeline & HITL Approve/Reject), `Visualization.jsx` (Biểu đồ Recharts), `Configuration.jsx` (Ngưỡng `min_margin` & CPI).
3. **Hợp đồng dữ liệu:** Giao tiếp qua `frontend/src/api.js` (`API_BASE_URL`) và bộ nhớ đệm `dataCache.js`; polling trạng thái mỗi `4000ms` trong `App.jsx`.
4. **Tham số cấu hình:** Vite server port `:3000` (`frontend/vite.config.js`).
5. **Lý do thiết kế & Ngoại lệ:** Dùng `Promise.allSettled` khi polling để hiển thị trạng thái kết nối backend chính xác ngay cả khi một endpoint tạm chậm.
6. **Liên kết chéo:** [App.jsx](../frontend/src/App.jsx) | [AgentWorkspace.jsx](../frontend/src/pages/AgentWorkspace.jsx) | [Overview.jsx](../frontend/src/pages/Overview.jsx) | [ProductInsights.jsx](../frontend/src/pages/ProductInsights.jsx) | [Visualization.jsx](../frontend/src/pages/Visualization.jsx) | [Configuration.jsx](../frontend/src/pages/Configuration.jsx)

</details>

</details>

<details>
<summary><strong>Tầng 7: Kiểm thử Tự động, Kiểm toán & Báo cáo BI (<code>backend/tests/</code>, <code>scripts/</code>, <code>powerbi/</code>)</strong></summary>

<details>
<summary><code>backend/tests/</code> — 11 Bộ Kiểm thử Unit &amp; Integration (<code>pytest</code> — 19 Tests)</summary>

1. **Vai trò & Vị trí:** Đảm bảo tính đúng đắn của thuật toán CPI, anomaly filter, margin floor, toàn bộ FastAPI endpoints và HITL workflow.
2. **Logic cốt lõi:** `conftest.py` cung cấp fixture `db_session` dùng SQLite in-memory (`StaticPool`), phân tách 5 unit test suites (`tests/unit/`) và 6 integration test suites (`tests/integration/`, bao gồm `test_full_app_endpoints.py` chạy trực tiếp qua `TestClient(app.main:app)`).
3. **Hợp đồng dữ liệu:** Kiểm chứng trực tiếp trên SQLAlchemy `Session` và FastAPI `TestClient`.
4. **Tham số cấu hình:** `backend/pytest.ini` (`testpaths = tests`, `pythonpath = .`, `addopts = -v`).
5. **Lý do thiết kế & Ngoại lệ:** Dùng DB in-memory cô lập cho từng test case để không ảnh hưởng tới `backend/guardian.db`.
6. **Liên kết chéo:** [conftest.py](../backend/tests/conftest.py) | [test_full_app_endpoints.py](../backend/tests/integration/test_full_app_endpoints.py) | [pytest.ini](../backend/pytest.ini) | [DEPLOYMENT_AND_QA.md](DEPLOYMENT_AND_QA.md)

</details>

<details>
<summary><code>scripts/</code>, <code>powerbi/</code> &amp; <code>docs/reports/</code> — Tiện ích, Star Schema BI &amp; Kiểm toán Phát hành</summary>

1. **Vai trò & Vị trí:** Cung cấp script tạo mock data (`generate_mock_data.py`), xuất Star Schema Power BI (`export_powerbi_star_schema.py`), kiểm tra smoke backend (`test_backend.py`), xác minh Langfuse (`verify_langfuse_tracing.py`), mô hình DAX Power BI (`powerbi/dax_measures.dax`) và báo cáo kiểm toán (`docs/reports/`).
2. **Logic cốt lõi:** `powerbi/README.md` và `powerbi/dax_measures.dax` định nghĩa Star Schema (`dim_products` PK `id` + `fact_competitor_prices` + `fact_agent_actions`) và các công thức DAX (`Omnichannel CPI`, `Severe Undercut SKUs`, `Gross Margin %`).
3. **Hợp đồng dữ liệu:** Đọc/ghi trực tiếp tới `data/processed/*.csv` và xuất `powerbi/data/{dim_products,fact_competitor_prices,fact_agent_actions}.csv`.
4. **Tham số cấu hình:** `BACKEND_BASE_URL` mặc định `http://127.0.0.1:8001` trong `verify_langfuse_tracing.py`.
5. **Lý do thiết kế & Ngoại lệ:** `verify_langfuse_tracing.py` trả về exit code `0` chỉ khi `last_trace_url` được ghi nhận thành công.
6. **Liên kết chéo:** [generate_mock_data.py](../scripts/generate_mock_data.py) | [export_powerbi_star_schema.py](../scripts/export_powerbi_star_schema.py) | [verify_langfuse_tracing.py](../scripts/verify_langfuse_tracing.py) | [powerbi/README.md](../powerbi/README.md) | [dax_measures.dax](../powerbi/dax_measures.dax) | [Project Audit](reports/261205_1616_project-completion-audit.md) | [Release Sign-Off](reports/261205_1956_final-release-signoff.md)

</details>

</details>

---

## Phần 4: Ma trận Thống kê Module & Trạng thái Kiểm thử (`Inventory Matrix`)

| Tầng | Module / Thư mục | Tệp Kiểm chứng (`backend/tests/`) | Trạng thái Hiện tại |
|---|---|---|---|
| **Tầng 1** | `configs/*.yaml`, `config.py`, `schemas.py`, `.agent/` | Gián tiếp qua toàn bộ unit & integration tests | Sẵn sàng |
| **Tầng 2** | `db/models.py`, `demo_seed.py`, `startup_bootstrap.py` | `integration/test_demo_seed.py`, `unit/test_startup_bootstrap.py` | **PASSED** |
| **Tầng 3** | `data_ingestion.py`, `platform_mappers.py`, `scraper/` | `unit/test_ingestion_and_mapping.py` | **PASSED** |
| **Tầng 4** | `data_quality.py`, `channel_intelligence.py`, `cpi_calculator.py`, `business_kpis.py` | `unit/test_channel_intelligence.py`, `unit/test_business_kpis.py` | **PASSED** (`2/2` unit tests passed) |
| **Tầng 5** | `agents/{orchestrator,market_observer,margin_guardian,supplier_negotiator}/`, `runtime_support.py` | `unit/test_agent_decisions.py`, `integration/test_live_runtime.py` | **PASSED** |
| **Tầng 6** | `main.py`, `routes/*.py`, `frontend/src/` | `integration/test_agent_actions.py`, `integration/test_alert_routes.py`, `integration/test_product_routes.py`, `integration/test_full_app_endpoints.py` | **PASSED** (Backend full-app + route integration tests) |
| **Tầng 7** | `backend/tests/{unit,integration}/`, `scripts/`, `powerbi/`, `docs/reports/` | `python -m pytest` trong `backend/` | **19/19 PASSED** (`11` suites: `6` integration, `5` unit) |
