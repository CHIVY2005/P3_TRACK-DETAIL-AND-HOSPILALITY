# WORKSPACE AUDIT REPORT

Báo cáo này là một "context capsule" cô đọng nhưng bám sát code thực tế của workspace hiện tại. Mọi nhận định dưới đây đều dựa trên file nguồn đã quét, không dựa trên giả định.

## 1. Tổng quan Kiến trúc & Tech Stack

- Backend chạy bằng `FastAPI` + `Uvicorn`, và cổng mặc định là `8001`.
  - Nguồn xác nhận: `start.sh` set `BACKEND_PORT=8001`.
  - `backend/app/main.py` cũng ghép router theo prefix `/api/v1`.
- Frontend là `React 18` + `Vite`, dùng:
  - `axios` cho API calls
  - `recharts` cho chart
  - `lucide-react` cho icon
- Port frontend mặc định là `3000` từ `frontend/vite.config.js` và `start.sh`.
- Database setup:
  - `backend/app/config.py` mặc định `USE_SQLITE=True`, nên local runtime dùng file `backend/guardian.db`.
  - Nếu tắt `USE_SQLITE`, code chuyển sang PostgreSQL qua `DATABASE_URL`/`DB_URL` hoặc chuỗi split `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.
  - `docker-compose.yml` provision sẵn `Postgres 15`, `Redis 7`, và `pgAdmin`.
- Khởi tạo schema:
  - `backend/app/main.py` gọi `Base.metadata.create_all(bind=engine)` khi app start.
  - Không thấy thư mục Alembic/migrations trong workspace hiện tại.

## 2. Đường ống Dữ liệu (Data Pipeline) & Database Schema

### Core DTOs / Schemas

File `backend/app/schemas.py` đang định nghĩa các DTO chính sau:

- `ProductBase`, `ProductCreate`, `ProductUpdate`, `Product`, `ProductDetail`
- `CompetitorPriceBase`, `CompetitorPriceCreate`, `CompetitorPrice`
- `PricingIndexBase`, `PricingIndex`
- `AlertBase`, `Alert`, `AlertProductRef`
- `OverviewStats`
- `ChannelPricingIndex`, `ChannelIntelligenceSummary`, `ChannelIntelligence`
- `AgentActionBase`, `AgentAction`
- `AgentTaskBase`, `AgentTask`
- `AgentConfig`
- `AgentBriefingSummary`, `AgentBriefingChannel`, `AgentBriefingPriority`, `AgentBriefing`
- `ScrapeSample`, `ScrapeSampleMatch`

### Bảng chính trong PostgreSQL / SQLAlchemy model

`backend/app/db/models.py` khai báo các bảng:

- `products`
- `competitor_prices`
- `competitor_links`
- `pricing_indices`
- `alerts`
- `agent_tasks`
- `agent_actions`

### Lưu EAN-13 / Barcode

- Hiện tại barcode được lưu thẳng vào `Product.barcode`:
  - kiểu `String(50)`
  - `unique=True`
  - `index=True`
  - `nullable=False`
- Khi import dataset, `backend/app/services/data_ingestion.py` map nhiều alias cho barcode:
  - `barcode`, `ean`, `sku_code`, `product_code`, `ma_san_pham`
- Kết luận thực tế:
  - EAN-13 không có bảng riêng.
  - Không thấy validator chuyên dụng kiểm tra chuẩn EAN-13 checksum.
  - Code đang coi barcode là định danh chuỗi nghiệp vụ.

### Vector embeddings

- Không tìm thấy implementation vector embeddings trong code runtime.
- Không có:
  - model embedding
  - table vector riêng
  - `pgvector` integration trong code backend
- Có nhắc `pgvector` trong tài liệu markdown, nhưng phần code hiện tại chưa có pipeline đó.

### Luồng dữ liệu chính

1. Import catalog bằng `POST /api/v1/products/import-dataset` hoặc `POST /api/v1/products/import-csv`.
2. `backend/app/services/data_ingestion.py`:
   - đọc CSV/JSON
   - normalize field alias
   - validate barcode, name, category, guardian_price
   - reset operational tables
   - tạo `Product` và `CompetitorLink`
3. Scraper ghi `CompetitorPrice`
4. `backend/app/services/cpi_calculator.py` tính CPI + alerts + `PricingIndex`
5. `backend/app/routes/agent.py` và `backend/app/services/agent_runtime.py` tạo `AgentTask` / `AgentAction`
6. Frontend poll các endpoint cache-heavy qua `response_cache`

## 3. Cơ chế Scraping & Fallback

### File chứa code scraping

- `backend/app/scraper/scraper_engine.py`

File này chứa toàn bộ các nhánh scrape hiện tại:

- `scrape_via_apify()`
- `scrape_via_brightdata()`
- `scrape_via_pharmacity_api()`
- `scrape_via_crawl4ai()`
- `scrape_via_playwright()`
- `simulate_competitor_price()` làm fallback cuối

### Cách hoạt động hiện tại

- `COMPETITORS` hiện tại là:
  - `Shopee`
  - `Lazada`
  - `Pharmacity`
  - `Hasaki`
- Luồng fetch:
  1. Try Apify cho Shopee/Lazada nếu `APIFY_ENABLED=true` và có token hợp lệ.
  2. Try Bright Data / Playwright cho Hasaki.
  3. Try Pharmacity API / Crawl4AI cho Pharmacity.
  4. Nếu tất cả fail, rơi về `simulate_competitor_price()` để pipeline demo không chết.

### `APIFY_FALLBACK_TO_FIXTURE`

- Không thấy biến môi trường `APIFY_FALLBACK_TO_FIXTURE` trong code runtime.
- Không có nhánh logic nào đọc mock JSON theo tên biến đó.
- Fallback fixture/offline sample hiện được triển khai theo một hướng khác:
  - `backend/app/routes/scraper.py` expose `GET /api/v1/scraper/branch-samples`
  - `backend/app/services/scraped_samples.py` đọc hai file JSON dataset ở root:
    - `dataset_shopee-scraper_2026-07-06_05-01-14-978.json`
    - `dataset_shopee-scraper_2026-07-06_04-32-31-501.json`
  - Service này còn match title của sample với catalog nội bộ để tạo context demo.

### Cơ chế phòng thủ hiện có

- `APIFY_ENABLED` là cờ thật đang bảo vệ chi phí:
  - nếu false hoặc thiếu token, `scrape_via_apify()` trả `None`
  - pipeline sẽ chuyển sang fallback khác
- `simulate_competitor_price()` tạo giá deterministic theo:
  - ngày hiện tại
  - barcode
  - competitor name

## 4. Hệ thống Multi-Agent Workflow

### Các agent và file tương ứng

- `Market Observer`
  - `backend/app/agents/market_observer/market_observer_tools.py`
  - `backend/app/agents/market_observer/market_observer_agent.py`
- `Margin Guardian`
  - `backend/app/agents/margin_guardian/margin_guardian_tools.py`
  - `backend/app/agents/margin_guardian/margin_guardian_agent.py`
- `Supplier Negotiator`
  - `backend/app/agents/supplier_negotiator/supplier_negotiator_tools.py`
  - `backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py`
- Orchestrator
  - `backend/app/agents/orchestrator/agent_orchestrator.py`
- Shared runtime / tracing
  - `backend/app/agents/shared/runtime_support.py`

### Logic hiện tại trong code

- `Market Observer`
  - lấy latest clean observations theo product/channel
  - chọn reference price phù hợp với loại alert
  - build alert decision context
- `Margin Guardian`
  - dùng `LangGraph` nếu có, nếu không thì fallback sequence thuần Python
  - flow: `margin_analysis -> determine_strategy -> apply_auto_match | supplier_negotiation`
  - quyết định hoàn toàn rule-based:
    - tính `margin_if_matched_pct`
    - so với `min_margin` trong `backend/data/config.json`
    - đủ margin thì `match`
    - không đủ margin thì `negotiate`
- `Supplier Negotiator`
  - không có LLM call
  - dùng policy template theo brand để dựng email draft
- `Orchestrator`
  - chạy qua unresolved alerts
  - chọn alert ưu tiên
  - gọi Margin Guardian
  - tạo `AgentAction`:
    - `AUTO_PRICE_MATCH`
    - `SUPPLIER_EMAIL_DRAFT`
  - dedupe action đang pending theo `product_id + action_type`

### Trạng thái viết code hiện tại

- Logic quyết định đã viết đến mức vận hành được demo end-to-end.
- Chưa thấy:
  - LLM-based reasoning loop thật
  - queue worker tách rời
  - persistence cho memory dài hạn của agent
- Langfuse tracing là optional:
  - có thì trace
  - không có thì vẫn chạy

## 5. Giao diện Mission Control (Frontend)

### File chính

- Shell / tab navigation:
  - `frontend/src/App.jsx`
- Mission Control / dashboard:
  - `frontend/src/pages/Overview.jsx`
- SKU drill-down:
  - `frontend/src/pages/ProductInsights.jsx`
- Visualization:
  - `frontend/src/pages/Visualization.jsx`
- Agent console:
  - `frontend/src/pages/AgentWorkspace.jsx`
- Operations config / dataset import:
  - `frontend/src/pages/Configuration.jsx`

### Biểu đồ / dashboard / nút điều khiển đã có

- `Overview.jsx`
  - KPI cards
  - alert feed
  - decision audit trail
  - priority queue
  - bar chart CPI theo channel
  - promotion intelligence list
  - nút:
    - `Refresh channels`
    - `Run pricing agent`
    - resolve alert bằng icon button
- `Visualization.jsx`
  - bar chart so sánh `avg_guardian_price` vs `avg_net_price`
  - bar chart cost scrape theo channel
  - bảng cost breakdown
- `ProductInsights.jsx`
  - line chart lịch sử giá
  - table competitor net price
  - search SKU/barcode
- `AgentWorkspace.jsx`
  - terminal-style console
  - reasoning cards
  - action queue
  - approve/reject cho `AUTO_PRICE_MATCH`
  - modal xem email draft cho `SUPPLIER_EMAIL_DRAFT`
- `Configuration.jsx`
  - form sửa threshold
  - upload CSV/JSON dataset
  - reload demo dataset

### Ghi chú về "Sync Now"

- Không thấy nút nào có đúng label `Sync Now` trong frontend hiện tại.
- Action gần nhất về mặt nghiệp vụ là:
  - `Refresh channels` trong `frontend/src/pages/Overview.jsx`
  - backend sync endpoint `POST /api/sync-price/{barcode}`
- Nếu kỳ vọng có một nút sync theo barcode ngay trên UI, hiện code chưa có control đó.

## 6. Blockers & TODOs

### Quét TODO / FIXME / pass

- Không thấy comment `TODO` hoặc `FIXME` trong code runtime chính.
- Không thấy hàm rỗng kiểu `def ...: pass`.
- Có một số `pass` hoặc silent fallback cần lưu ý:
  - `backend/app/config.py:107`
  - `backend/app/schemas.py:73`
  - `backend/app/routes/products.py:58`
  - `backend/app/scraper/scraper_engine.py:123`

### Ý nghĩa thực tế của các điểm này

- `backend/app/routes/products.py:58`
  - nếu `calculate_cpi_for_product()` lỗi sau khi tạo product, lỗi bị nuốt.
  - product vẫn được tạo nhưng CPI/alert có thể chưa đồng bộ ngay.
- `backend/app/config.py:107`
  - lỗi đọc `config.json` sẽ âm thầm trả default config.
  - an toàn cho demo, nhưng dễ che lỗi cấu hình.
- `backend/app/schemas.py:73`
  - đây chỉ là placeholder `pass` cho `ProductCreate`, không phải blocker.
- `backend/app/scraper/scraper_engine.py:123`
  - một nhánh `except (TypeError, ValueError): pass` trong scoring.
  - đây là soft-fail để giữ pipeline chạy, không phải missing feature.

### Blocker kỹ thuật thực sự trước demo

- Không có migration system riêng.
- Không có vector embedding / pgvector runtime.
- Không có `APIFY_FALLBACK_TO_FIXTURE` đúng như tên biến trong yêu cầu.
- Offline sample fallback đang là endpoint riêng, không phải một env flag chốt cứng trong scraper.
- UI chưa có nút sync theo barcode nếu đó là một tiêu chí demo bắt buộc.

## 7. Ghi chú ngắn cho AI kế tiếp

- Nếu cần hiểu dòng chảy dữ liệu, hãy bắt đầu từ:
  - `backend/app/main.py`
  - `backend/app/routes/products.py`
  - `backend/app/services/data_ingestion.py`
  - `backend/app/scraper/scraper_engine.py`
  - `backend/app/services/cpi_calculator.py`
  - `backend/app/routes/agent.py`
- Nếu cần hiểu UI:
  - `frontend/src/App.jsx`
  - `frontend/src/pages/Overview.jsx`
  - `frontend/src/pages/AgentWorkspace.jsx`
  - `frontend/src/pages/ProductInsights.jsx`
