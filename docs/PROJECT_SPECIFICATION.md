# Đặc tả Yêu cầu Phần mềm & Kiến trúc Hệ thống (SRS/SDD)
## Dự án: `guardian-pricing-os` (`AABW26-RHP3`)

---

## 1. Tổng quan Dự án & Bài toán Nghiệp vụ (Executive Summary & Problem Scope)

### 1.1 Bối cảnh & Mục tiêu
**`guardian-pricing-os`** (mã dự án: **`AABW26-RHP3`**) là nền tảng **Omnichannel Price Intelligence & Margin Protection OS** giải quyết bài toán **P3 — Giám sát giá đa kênh thời gian thực & Bảo vệ biên lợi nhuận bán lẻ** cho chuỗi bán lẻ dược mỹ phẩm **Guardian**.

Trong môi trường thương mại điện tử cạnh tranh cao, đối thủ liên tục tung voucher, flash sale hoặc phá giá sâu, trong khi việc theo dõi thủ công không kịp thời và việc giảm giá tự động không kiểm soát có thể làm thủng biên lợi nhuận gộp (`min_margin`). Hệ thống kết hợp:
1. **Thu thập dữ liệu đa kênh (Omnichannel Scraping & Ingestion)** với cơ chế lọc nhiễu thống kê.
2. **Động cơ định lượng (CPI & Margin Guardrails)** tính chỉ số cạnh tranh giá và phát hiện chênh lệch.
3. **Hệ thống Multi-Agent lai (`Perceive → Reason → Act → Verify`)** đề xuất khớp giá hoặc soạn thảo thư đàm phán nhà cung cấp.
4. **Cơ chế Human-in-the-Loop (HITL)** bắt buộc phê duyệt trước khi cập nhật giá hệ thống.

### 1.2 Quy mô Giám sát
- **Danh mục mục tiêu (`PRICING_TARGET_SKU_COUNT`):** `200` SKUs (`data/processed/sku_master.csv`).
- **6 Kênh đối thủ:** `Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki`, `Pharmacity` (`data/metadata/channel_inventory.csv`).
- **Độ phủ liên kết & Dữ liệu lịch sử:** `1,200` cặp SKU–Kênh (`200 × 6`) và `8,400` bản ghi giá lịch sử trong `data/processed/competitor_mock.csv` (`1,400` bản ghi/kênh).

---

## 2. Kiến trúc Hệ thống Tổng thể (System Architecture)

### 2.1 Tech Stack Thực tế (Verified SSOT)
- **Backend API:** FastAPI (`backend/app/main.py`), Uvicorn, Pydantic v2 (`pydantic-settings`), Python 3.11+.
- **Database & ORM:** SQLAlchemy 2.0 (`backend/app/db/session.py`), hỗ trợ **SQLite** (chế độ WAL, `PRAGMA synchronous=NORMAL`, `cache_size=-64000`, `temp_store=MEMORY` cho local/demo khi `USE_SQLITE=True`) và **PostgreSQL** (`psycopg2-binary` với `sslmode=require` khi `USE_SQLITE=False`).
- **Scraping & Data Extraction:** Hybrid Engine (`backend/app/scraper/scraper_engine.py`) kết hợp Public JSON API (`Hasaki`, `Pharmacity`), `apify-client`, `playwright`, `crawl4ai`, `beautifulsoup4`, `requests` và fallback xác định.
- **Observability & Workflow:** `langfuse` (`backend/app/agents/shared/runtime_support.py`), `langgraph`.
- **Frontend (Mission Control):** React 18 (`^18.2.0`), Vite (`^4.4.5`), Axios (`^1.4.0`), Recharts (`^2.7.2`), Lucide React (`^0.263.0`).
- **Testing:** `pytest` (`backend/pytest.ini`, phân tách `unit/` và `integration/`), `httpx` / FastAPI `TestClient`.

### 2.2 Cấu trúc Thư mục Chính
```text
guardian-pricing-os/
├── .agent/                  # Governance: ADR-001, ADR-002, Coding Standards, System Spec
├── assets/                  # Visual assets (architecture_multi_agent, mission_control_overview, hitl_agent_workspace, langfuse_trace_audit, powerbi_executive_dashboard)
├── backend/
│   ├── app/
│   │   ├── agents/          # orchestrator/, market_observer/, margin_guardian/, supplier_negotiator/, shared/
│   │   ├── db/              # session.py, models.py
│   │   ├── routes/          # products.py, pricing.py, alerts.py, scraper.py, agent.py, sync.py
│   │   ├── scraper/         # scraper_engine.py
│   │   ├── services/        # platform_mappers, cpi_calculator, data_quality, channel_intelligence, business_kpis, data_ingestion, ...
│   │   ├── config.py        # BaseSettings + config.json + scrape_cost_per_platform
│   │   ├── schemas.py       # Pydantic v2 schemas
│   │   └── main.py          # FastAPI app, CORS, GZip, router registration, lifecycle hooks
│   ├── data/                # config.json, knowledge/supplier_policies.txt, fixtures
│   ├── pytest.ini
│   └── tests/               # conftest.py, unit/, integration/
├── configs/                 # pricing_rules.yaml, channels.yaml
├── data/
│   ├── raw/                 # Raw scraper JSON dumps
│   ├── processed/           # sku_master.csv, competitor_mock.csv, five_sku_dataset.json
│   └── metadata/            # channel_inventory.csv
├── docs/                    # SRS/SDD, Knowledge Map, Architecture, QA, archive/, templates
├── frontend/src/            # App.jsx, api.js, dataCache.js, pages/ (5 màn hình Mission Control)
├── powerbi/                 # Star Schema & DAX KPI guide (README.md)
└── scripts/                 # generate_mock_data.py, verify_langfuse_tracing.py, test_*.py
```

### 2.3 Luồng Dữ liệu & Agent Pipeline (Mermaid)
```mermaid
flowchart TD
    A["CSV/JSON Upload hoặc Demo Seed<br/>(data/processed/sku_master.csv)"] --> B["Data Ingestion & Normalization<br/>(data_ingestion.py, EAN-13 str)"]
    B --> C["Link Discovery & Hybrid Scraper<br/>(Hasaki/Pharmacity API, Apify/Playwright)"]
    C --> D["Platform Mapper & Anomaly Filter<br/>(Net Price, >50% jump -> is_suspicious)"]
    D --> E["SQLAlchemy DB<br/>(products, competitor_prices, competitor_links)"]
    E --> F["CPI & Alert Engine<br/>(cpi_calculator.py, ±10% CPI, >20% undercut)"]
    F --> G["Multi-Agent Orchestrator<br/>(Perceive -> Reason -> Act)"]
    G --> H{"Margin If Matched >= min_margin?"}
    H -- "Có (>= 15%)" --> I["MarginGuardian: Tạo AUTO_PRICE_MATCH<br/>(status = Pending)"]
    H -- "Không (< 15%)" --> J["SupplierNegotiator: Tra cứu supplier_policies.txt<br/>Tạo SUPPLIER_EMAIL_DRAFT (status = Pending)"]
    I --> K["Mission Control HITL<br/>(APPROVE / REJECT)"]
    J --> K
    K -- "APPROVE (AUTO_PRICE_MATCH)" --> L["Cập nhật guardian_price & Tính lại CPI"]
```

---

## 3. Đặc tả Dữ liệu & Lược đồ Cơ sở dữ liệu (Data Model & Ingestion Pipeline)

### 3.1 Lược đồ Cơ sở dữ liệu (`backend/app/db/models.py`)

> **Lưu ý chuẩn hóa tên bảng:** Trong tài liệu thiết kế sơ khai thường gọi là `sku_master` và `price_history`; trong mã nguồn SQLAlchemy thực tế (`models.py`), các bảng tương ứng là `products` và `competitor_prices`.

| Bảng (`__tablename__`) | Model Class | Các cột chính & Kiểu dữ liệu | Quan hệ / Ghi chú |
|---|---|---|---|
| `products` | `Product` | `id` (PK, Integer), `barcode` (`String(50)`, unique, not null), `name` (`String(255)`), `category` (`String(100)`), `guardian_price` (`Float`, not null), `cost_price` (`Float`, default `0.0`), `image_url` (`String(500)`), `description` (`Text`), `created_at`, `updated_at` | Cascade delete tới `competitor_prices`, `competitor_links`, `pricing_indices`, `alerts` |
| `competitor_links` | `CompetitorLink` | `id` (PK), `product_id` (FK → `products.id`), `platform` (`String(100)`), `url` (`String(500)`), `discovery_method` (`String(50)`, default `"manual"`), `created_at`, `updated_at` | Lưu URL theo dõi cho từng kênh đối thủ |
| `competitor_prices` | `CompetitorPrice` | `id` (PK), `product_id` (FK → `products.id`), `competitor_name` (`String(100)`), `raw_price` (`Float`), `discount` (`Float`, default `0.0`), `net_price` (`Float`), `stock_status` (`String(50)`, default `"IN_STOCK"`), `is_suspicious` (`Boolean`, default `False`), `voucher_details` (`String(255)`), `promo_mechanics` (`String(255)`), `url` (`String(500)`), `scrape_cost` (`Float`, default `0.0`), `scraped_at` (`DateTime`) | Lưu lịch sử giá cào được và chi phí scrape (VND) |
| `pricing_indices` | `PricingIndex` | `id` (PK), `product_id` (FK → `products.id`), `competitor_index` (`Float`), `average_competitor_price` (`Float`), `recommendation` (`String(100)`), `updated_at` | Lưu chỉ số CPI và khuyến nghị định giá |
| `alerts` | `Alert` | `id` (PK), `product_id` (FK → `products.id`), `alert_type` (`String(50)`), `message` (`Text`), `severity` (`String(20)`: `Low`/`Medium`/`High`), `is_resolved` (`Boolean`, default `False`), `created_at` | Cảnh báo `Overpriced`, `Underpriced`, `Competitor Undercutting` |
| `agent_tasks` | `AgentTask` | `id` (PK), `objective` (`String(255)`), `status` (`String(50)`: `Pending`/`Running`/`Completed`/`Failed`), `logs` (`Text`), `started_at`, `completed_at` | Nhật ký thực thi mỗi chu kỳ Multi-Agent |
| `agent_actions` | `AgentAction` | `id` (PK), `task_id` (FK → `agent_tasks.id`), `product_id` (FK → `products.id`), `action_type` (`String(100)`), `description` (`Text`), `status` (`String(50)`: `Pending`/`Approved`/`Rejected`/`Executed`), `data` (`Text`/JSON), `created_at` | Hàng đợi HITL (`AUTO_PRICE_MATCH`, `SUPPLIER_EMAIL_DRAFT`) |

### 3.2 Quy tắc Bảo toàn EAN-13 & Ingestion (`data_ingestion.py`, `platform_mappers.py`)
1. **Bảo toàn mã vạch EAN-13:** Toàn bộ pipeline (`csv.DictReader`, `pandas.read_csv(..., dtype=str)`, `Product.barcode: String(50)`) bắt buộc xử lý `barcode` dưới dạng **chuỗi (`str`)** để không mất số `0` ở đầu hoặc bị chuyển sang ký hiệu khoa học.
2. **Ánh xạ trường linh hoạt (`FIELD_ALIASES`):** Hỗ trợ tự động nhận diện các tên cột biến thể (`ean`, `sku_code`, `ma_san_pham` → `barcode`; `gia_ban`, `selling_price` → `guardian_price`; `gia_von`, `cost` → `cost_price`) và các cột URL của 6 nền tảng (`PLATFORM_URL_FIELDS`).
3. **Làm sạch giá & Chuẩn hóa nền tảng (`platform_mappers.py`):**
   - `_to_float()` xử lý định dạng số Việt Nam (dấu `.` phân tách hàng nghìn vs. dấu `,` thập phân 1–2 chữ số).
   - `_voucher_amount_from_text()` dùng regex `(\d+(?:[.,]\d+)?)\s*k\b` để trích xuất giá trị voucher dạng `"30k"` → `30,000.0 VND`.
   - Hỗ trợ chia giá combo/bundle (`bundle_price / bundle_quantity`) và chuẩn hóa trạng thái tồn kho (`OUT_OF_STOCK` vs. `IN_STOCK`).

---

## 4. Đặc tả Thuật toán Định lượng & Quy tắc Nghiệp vụ (Quantitative Logic & Business Rules)

### 4.1 Giá Ròng (Net Price) & Bộ lọc Dị thường (Anomaly Filter)
- **Net Price (`platform_mappers.py`):**
  $$\text{Net Price} = \max(\text{Sale Price} - \text{Voucher Amount}, 0)$$
  (Nếu payload đã có `effective_price` hoặc `net_price` thì ưu tiên sử dụng trực tiếp).
- **Kiểm tra Dị thường Thống kê (`cpi_calculator.py::check_price_anomaly`):**
  - So sánh `new_net_price` với trung bình `10` bản ghi lịch sử gần nhất (không bị đánh dấu suspicious) của cùng `(product_id, competitor_name)`.
  - Nếu độ lệch vượt quá **`> 50%`**, bản ghi bị gắn cờ `is_suspicious = True` và **bị loại khỏi** phép tính CPI cũng như các cảnh báo tự động.

### 4.2 Chỉ số Cạnh tranh Giá (CPI) & Cảnh báo (`cpi_calculator.py`)
- Chỉ sử dụng quan sát mới nhất trên mỗi kênh (`get_latest_channel_observations`) thỏa mãn: `stock_status != "OUT_OF_STOCK"`, `net_price is not None`, `not is_suspicious`.
- **Công thức CPI:**
  $$\text{CPI} = \left(\frac{\text{Guardian Price}}{\text{Average Competitor Net Price}}\right) \times 100$$
- **Ngưỡng Cảnh báo (`backend/app/config.py` & `backend/data/config.json`):**
  - `overprice_threshold = 0.10` (`CPI > 110.0`) → Khuyến nghị `"Lower Price"`, tạo Alert `Overpriced` (`severity="Medium"`).
  - `underprice_threshold = 0.10` (`CPI < 90.0`) → Khuyến nghị `"Increase Price"`, tạo Alert `Underpriced` (`severity="Medium"`).
  - Trong khoảng `[90.0, 110.0]` → `"Maintain Price"`.
  - **Cảnh báo Phá giá Sâu (Competitor Undercutting):** Với từng kênh đối thủ, tính:
    $$\text{cheaper\_ratio} = \frac{\text{Guardian Price} - \text{Competitor Net Price}}{\text{Guardian Price}}$$
    Nếu `cheaper_ratio > 0.10` → tạo Alert `Competitor Undercutting`; nếu **`cheaper_ratio > 0.20` (`> 20%`)** → gắn mức độ **`severity = "High"`**, ngược lại `"Medium"`.

### 4.3 Độ tươi Dữ liệu (Freshness SLA) & Điểm Chất lượng Dữ liệu (`data_quality.py`)
- **Freshness SLA:** `PRICING_FRESHNESS_HOURS = 24` giờ.
- **Công thức `data_quality_pct`:**
  $$\text{Data Quality (\%)} = 0.35 \times \text{Coverage\%} + 0.30 \times \text{Validity\%} + 0.25 \times \text{Freshness\%} + 0.10 \times \text{LinkCoverage\%}$$
  - Nhãn tin cậy (`confidence_label`): `High` (`>= 80%`), `Medium` (`>= 60%`), `Low` (`< 60%`).

### 4.4 Kiểm tra Biên Lợi nhuận (`margin_guardian_agent.py`)
- **Biên lợi nhuận hiện tại:**
  $$\text{current\_margin\_pct} = \frac{\text{guardian\_price} - \text{cost\_price}}{\text{guardian\_price}} \times 100$$
- **Biên lợi nhuận nếu khớp giá đối thủ (`margin_if_matched_pct`):**
  $$\text{margin\_if\_matched\_pct} = \frac{\text{competitor\_price} - \text{cost\_price}}{\text{competitor\_price}} \times 100$$
- **Ngưỡng sàn động (`min_margin`):** Đọc từ `backend/data/config.json` (mặc định `0.15` tương đương **`15.0%`**).

---

## 5. Kiến trúc Multi-Agent & Luồng Thực thi (Multi-Agent Workflow)

Hệ thống vận hành theo chu trình **`Perceive → Reason → Act → Verify`** trong `backend/app/agents/`:

1. **`AgentOrchestrator` (`orchestrator/agent_orchestrator.py`):**
   - Khởi tạo `AgentTask`, điều phối vòng lặp `run_agentic_optimization_loop(db, task_id, refresh_market_data, max_alerts=6)`.
   - Chống trùng lặp đề xuất: kiểm tra nếu đã có `AgentAction` trạng thái `Pending` cho cùng `(product_id, action_type)` thì tái sử dụng, không tạo trùng.
2. **`MarketObserverAgent` (`market_observer/market_observer_agent.py`, `market_observer_tools.py`):**
   - **Perceive:** Gọi `refresh_market_prices()` (nếu `refresh_market_data=True`) hoặc dùng dữ liệu hiện có.
   - Lọc giá sạch qua `is_clean_price()` (khác OOS, `net_price > 0`, `not is_suspicious`) và chọn giá tham chiếu quyết định bằng `select_reference_price()`.
3. **`MarginGuardianAgent` (`margin_guardian/margin_guardian_agent.py`, `margin_guardian_tools.py`):**
   - **Reason:** Gọi tool `compute_margin_scenarios` tính `current_margin_pct`, `margin_if_matched_pct`, `price_gap_pct`.
   - **Branching Logic (`determine_strategy`):**
     - Nếu `margin_if_matched_pct >= min_margin * 100`: chọn **`strategy = "match"`**, gọi tool `adjust_system_price` (`propose_price_match`) tạo `AgentAction` loại **`AUTO_PRICE_MATCH`** (`status = "Pending"`).
     - Nếu `margin_if_matched_pct < min_margin * 100`: chọn **`strategy = "negotiate"`**, chuyển giao cho `SupplierNegotiatorAgent`.
4. **`SupplierNegotiatorAgent` (`supplier_negotiator/supplier_negotiator_agent.py`, `supplier_negotiator_tools.py`):**
   - **Act:** Gọi tool `query_supplier_policy` (`lookup_supplier_policy`) tra cứu điều khoản bảo vệ giá trong `backend/data/knowledge/supplier_policies.txt` (La Roche-Posay / L'Oreal, Bioderma, Anessa / Shiseido, Durex / Reckitt).
   - Gọi tool `generate_supplier_negotiation_draft` (`generate_supplier_email`) tạo `AgentAction` loại **`SUPPLIER_EMAIL_DRAFT`** (`status = "Pending"`).

---

## 6. Quản trị Rủi ro, Giám sát & Giao diện Điều hành (Governance, Observability & Mission Control)

### 6.1 Máy trạng thái Human-in-the-Loop (HITL)
- Mọi hành động do Agent sinh ra đều khởi tạo với `status = "Pending"` và **không bao giờ tự động ghi đè giá bán**.
- Người vận hành thực hiện:
  - **`POST /api/v1/agent/actions/{action_id}/approve`:** Nếu là `AUTO_PRICE_MATCH`, cập nhật `Product.guardian_price = new_price`, gọi `calculate_cpi_for_product()` tính lại CPI và chuyển trạng thái thành `Approved`.
  - **`POST /api/v1/agent/actions/{action_id}/reject`:** Chuyển trạng thái thành `Rejected`, giữ nguyên giá hiện hành.

### 6.2 Giám sát Langfuse (`backend/app/agents/shared/runtime_support.py`)
- Tự động chuẩn hóa `LANGFUSE_HOST` / `LANGFUSE_BASE_URL` và kiểm tra credentials hợp lệ (`_has_langfuse_credentials()`).
- Bọc toàn bộ chu kỳ `AgentOrchestrator` bằng `langfuse.start_as_current_observation(as_type="span", name="pricing-agent-run")` và lưu `last_trace_id` / `last_trace_url` trong live runtime snapshot (`/api/v1/agent/runtime-status`).

### 6.3 Bảng Tham chiếu REST API (`backend/app/routes/`)

| Nhóm Router | Prefix | Endpoints Chính |
|---|---|---|
| `products` | `/api/v1/products` | `GET /`, `GET /{product_id}`, `POST /`, `PUT /{product_id}`, `DELETE /{product_id}`, `POST /import-csv`, `POST /import-dataset`, `POST /seed-demo` |
| `pricing` | `/api/v1/pricing` | `GET /channel-index`, `GET /visualization`, `GET /overview`, `GET /cpi-index` |
| `alerts` | `/api/v1/alerts` | `GET /`, `POST /{alert_id}/resolve` |
| `scraper` | `/api/v1/scraper` | `POST /trigger`, `GET /status`, `GET /branch-samples` |
| `agent` | `/api/v1/agent` | `POST /run`, `GET /briefing`, `GET /tasks`, `GET /tasks/{task_id}`, `GET /actions`, `POST /actions/{action_id}/approve`, `POST /actions/{action_id}/reject`, `GET /config`, `POST /config`, `GET /runtime-status`, `GET /kpis` |
| `sync` | `/api` | `POST /sync-price/{barcode}` |

### 6.4 Giao diện Mission Control (`frontend/src/App.jsx` & `frontend/src/pages/`)
1. **Pricing Command (`Overview.jsx`):** Tổng quan CPI, phân bố danh mục, cảnh báo nghiêm trọng.
2. **SKU Insights (`ProductInsights.jsx`):** Chi tiết từng SKU, so sánh giá 6 kênh đối thủ, import dataset.
3. **Agent Workspace (`AgentWorkspace.jsx`):** Theo dõi trạng thái live của 4 Agent, nhật ký suy luận và hàng đợi phê duyệt HITL (`Approve` / `Reject`).
4. **Visualization (`Visualization.jsx`):** Biểu đồ trực quan hóa dữ liệu giá & độ phủ kênh.
5. **Operations Config (`Configuration.jsx`):** Cấu hình ngưỡng `underprice_threshold`, `overprice_threshold`, `min_margin` và `custom_instruction`.

---

## 7. Kiểm thử & Tiêu chí Nghiệm thu (Verification & Acceptance Criteria)

### 7.1 Danh sách 10 Bộ Test (`backend/tests/`)
- **Unit Tests (`backend/tests/unit/`):**
  1. `test_agent_decisions.py` — Xác minh Agent chọn giá tham chiếu sạch mới nhất.
  2. `test_business_kpis.py` — Kiểm tra điểm chất lượng dữ liệu (`data_quality_pct`) và tổng hợp KPIs.
  3. `test_channel_intelligence.py` — Kiểm tra tính CPI theo từng kênh từ quan sát sạch mới nhất.
  4. `test_ingestion_and_mapping.py` — Kiểm tra tính `effective_price` sau voucher, bảo toàn catalog khi upload lỗi, parse số hàng nghìn kiểu Việt Nam.
  5. `test_startup_bootstrap.py` — Kiểm tra auto-seed cho môi trường demo/local và tắt ở production.
- **Integration Tests (`backend/tests/integration/`):**
  6. `test_agent_actions.py` — Xác minh HITL `approve` cập nhật `guardian_price` và tính lại CPI.
  7. `test_alert_routes.py` — Kiểm tra API `/alerts` sắp xếp theo mức độ nghiêm trọng nghiệp vụ.
  8. `test_demo_seed.py` — Xác minh seed đủ 200 SKUs và lịch sử 6 kênh từ `data/processed/`.
  9. `test_live_runtime.py` — Kiểm tra theo dõi live runtime tool events và handoff giữa các Agent.
  10. `test_product_routes.py` — Kiểm tra routing `/products/seed-demo` không bị bắt nhầm thành `{product_id}`.

### 7.2 Lệnh Chạy Kiểm thử
```bash
cd backend
python -m pytest
```
> **Ghi nhận hiện trạng kiểm thử:** Tại thời điểm lập đặc tả, **6/6 integration tests** và **9/10 unit tests** đạt (`PASSED`). Có 1 lỗi tồn đọng từ nhánh `main` tại `tests/unit/test_business_kpis.py::test_business_kpis_expose_decision_value_and_coverage` (`NameError: name 'quality' is not defined` ở `backend/app/agents/market_observer/market_observer_agent.py:124`).

