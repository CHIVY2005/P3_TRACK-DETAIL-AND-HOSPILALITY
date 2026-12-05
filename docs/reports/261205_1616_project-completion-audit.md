# BÁO CÁO KIỂM TOÁN TOÀN DIỆN MỨC ĐỘ HOÀN THIỆN DỰ ÁN (`PROJECT COMPLETION & READINESS AUDIT`)

## 1. Metadata & Executive Summary

| Thuộc tính kiểm toán | Giá trị xác thực từ hệ thống |
| :--- | :--- |
| **Tên dự án / Mã dự án** | `guardian-pricing-os` (`AABW26-RHP3` — Agentic AI Build Week 2026, Retail & Hospitality Problem 3) |
| **Thời điểm kiểm toán (Local Time)** | `2026-12-05 16:16 +07:00` (`261205_1616`) |
| **Nhánh Git đang kích hoạt (`HEAD`)** | `refactor/AABW26-RHP3_guardian-pricing-os` (đồng bộ với `origin/refactor/AABW26-RHP3_guardian-pricing-os`) |
| **Commit Hash hiện tại** | `655cb99b` (`update readme.md`) — trước đó là `8ad9ebe2` và `e61db8d8` (`refactor(workspace): restructure guardian-pricing-os worktree...`) |
| **Trạng thái Working Tree** | Clean (`nothing to commit, working tree clean`) |
| **Chế độ kiểm toán** | **100% Read-Only Forensic Audit** (Không chỉnh sửa bất kỳ mã nguồn, test, config hay tài liệu hiện hữu nào) |
| **Điểm hoàn thiện tổng thể (Weighted)** | **`67.0%`** (`WP01: 78%`, `WP02: 72%`, `WP03: 62%`, `WP04: 68%`, `WP05: 52%`) |
| **Kết luận sẵn sàng (Readiness Verdict)** | **`NO-GO` CHO PUBLIC RELEASE / LIVE DEMO** — Cần xử lý dứt điểm **8 lỗi `P0 Critical`** (chủ yếu phát sinh từ xung đột merge `cfda204f` và dịch chuyển cây thư mục `e61db8d8`) trước khi đóng gói bàn giao. |

### Tóm tắt điều hành (Executive Diagnosis)
Kiến trúc nền tảng của **`guardian-pricing-os`** đã được định hình rõ ràng và tái cấu trúc thư mục bài bản theo chuẩn `.agent/`, `configs/`, `data/{raw,processed,metadata}/`, `backend/`, `frontend/`, `scripts/`, `powerbi/`, `assets/`, `docs/`. Các chốt chặn nghiệp vụ cốt lõi như bảo toàn mã vạch `EAN-13` dạng chuỗi (`str`), công thức `Net Price` sau voucher, chỉ số `CPI` (mốc cân bằng `100.0`), sàn biên lợi nhuận tất định (`min_margin = 15%`) trong `MarginGuardianAgent` (LangGraph) và cổng phê duyệt `HITL` (`Pending` -> `Approved` / `Rejected`) đều đã có mã nguồn thực thi thực tế, đi kèm `15/16` bài test `pytest` đạt và bản build production `vite build` thành công (`0` lỗi cú pháp/bundling).

Tuy nhiên, quá trình kiểm toán pháp y (kết hợp chạy kiểm thử thực tế, quét bảng ký hiệu `AST/symtable` toàn bộ Python modules, đối chiếu từng lời gọi API giữa React ↔ FastAPI, kiểm tra nhị phân/thị giác các file ảnh trong `assets/` và rà soát `138` liên kết Markdown) đã phát hiện **2 nguyên nhân gốc rễ** gây đứt gãy luồng chạy thực tế (Runtime):
1. **Hồi quy do giải quyết xung đột merge chưa hoàn chỉnh tại commit `cfda204f`** (*"merge: integrate origin/main, prefer local (deploy-backend) code on conflict"*): Làm rơi rớt các hàm/biến liên kết giữa Backend và Frontend, dẫn tới **3 lỗi `NameError` ở Backend** (`run_market_observer_cycle`, `quality`, `build_business_kpis`), **2 lỗi `TypeError` sai số lượng tham số ở Scraper**, **mất lời gọi `ensure_startup_catalog()` trong `main.py`**, và **2 lỗi `ReferenceError` làm sập trắng trang chủ `Overview.jsx` (`businessKpis`, `API_ORIGIN`) dù `npm run build` vẫn báo pass**.
2. **Dịch chuyển đường dẫn dữ liệu & tài liệu chưa đồng bộ hết tại commit `e61db8d8`**: `scraped_samples.py` vẫn trỏ về thư mục gốc thay vì `data/raw/`; còn sót `17` liên kết Markdown hỏng (bao gồm `12` đường dẫn cứng `file:///c:/Users/ADMIN/...` từ máy cá nhân thành viên khác); thiếu `3/5` ảnh chụp màn hình bắt buộc trong `assets/`, trong khi ảnh `assets/mission_control_overview.png` hiện tại là **ảnh AI sinh giả lập bằng bảng Anh (`£`) cho ngành hàng Điện tử** thay vì giao diện Guardian Retail thực tế; và thư mục `powerbi/` mới chỉ có `README.md` (chưa có file `.pbix`/`.pbit`, đồng thời công thức DAX và khóa chính trong tài liệu đang lệch với schema CSV/DB thật).

---

## 2. Ma trận Kiểm toán theo Gói công việc (`WP01` – `WP05`)

> **Lưu ý về Quản trị Dự án (`Management Tracking Discrepancy`):** Quét toàn bộ kho mã nguồn cho thấy mã định danh `WP01`–`WP05` hiện **chỉ xuất hiện duy nhất ở dòng cuối `README.md:223`**. Các tài liệu `docs/PROJECT_SPECIFICATION.md` và `docs/KNOWLEDGE_MAP.md` theo dõi tiến độ theo 7 tầng kiến trúc (`Tầng 1`–`Tầng 7`), còn 3 thư mục quản trị `docs/reports/`, `docs/dev-logs/`, `docs/bug-fixes/` mới chỉ chứa 3 file `TEMPLATE-*.md` rỗng (chưa có nhật ký thực thi thực tế). Bảng dưới đây ánh xạ chuẩn xác từng hạng mục thuộc `WP01`–`WP05` đối chiếu với trạng thái được tuyên bố trong tài liệu.

| Mã WP | Hạng mục / Deliverable kiểm toán | Trạng thái thực tế | Bằng chứng xác thực (File, Dòng lệnh, Output) | Ghi chú sai lệch so với Tài liệu / Tracking |
| :--- | :--- | :---: | :--- | :--- |
| **`WP01`** | ORM Schema 7 bảng & bảo toàn `EAN-13` dạng chuỗi (`String`) | `DONE` | `backend/app/db/models.py:5-116` (`barcode = Column(String(50))` tại `L9`), `schemas.py:64`, `data_ingestion.py:121,157`, `demo_seed.py:45` dùng `csv.DictReader` (không dùng `pandas` ép kiểu `int`). | Khớp với `AGENTS.md:15` và `PROJECT_SPECIFICATION.md:88-100`. |
| **`WP01`** | Upload & chuẩn hóa catalog đa định dạng (`.csv` / `.json`) + chuẩn hóa `Net Price` sau voucher | `DONE` | `backend/app/services/data_ingestion.py:31-121`, `platform_mappers.py:5-87` (bóc voucher `"10k"/"20k"`, dấu chấm phân tách nghìn VN, `OUT_OF_STOCK`). Pass `3/3` unit tests tại `test_ingestion_and_mapping.py`. | Khớp với `KNOWLEDGE_MAP.md:372` (`PASSED`). |
| **`WP01`** | Dữ liệu chuẩn hóa `data/processed/` (`sku_master.csv`, `competitor_mock.csv`, `five_sku_dataset.json`) | `PARTIAL` | `demo_seed.py:26-27` đọc đúng `data/processed/`. Tuy nhiên: (1) **`sku_master.csv` có 9/200 SKU bị `guardian_price=0, cost_price=0.0`** (`id`: `6, 18, 43, 50, 65, 125, 134, 147, 157`) do lỗi biên giá `80..500` tại `scripts/generate_mock_data.py:22,130`; (2) `five_sku_dataset.json:38,64` gắn nhầm URL Pharmacity của thuốc nhỏ mắt Rohto & dầu gội Pantene cho sữa tắm Dove & dầu gội L'Oréal. | `KNOWLEDGE_MAP.md:371` ghi nhận `200 SKUs × 6 kênh (Sẵn sàng)` mà chưa phát hiện 9 dòng giá `0 VND`. |
| **`WP01`** | Tự động nạp dữ liệu mẫu khi khởi động (`startup_bootstrap.py`) | `BROKEN` | `backend/app/services/startup_bootstrap.py:13-50` viết đúng logic `ensure_startup_catalog()`, **nhưng `backend/app/main.py:73-76` (`on_startup`) không hề import hay gọi hàm này**; `app.state.bootstrap_status` (`main.py:92`) luôn trả về `None`. | Mâu thuẫn trực tiếp với `PROJECT_SPECIFICATION.md:206`, `KNOWLEDGE_MAP.md:134-138` và `DEPLOYMENT_AND_QA.md:5`. |
| **`WP01`** | Đọc mẫu dữ liệu thô từ `data/raw/` (`scraped_samples.py`) & dọn file dữ liệu cũ | `BROKEN` | `backend/app/services/scraped_samples.py:51,57` vẫn tìm `dataset_shopee-scraper_*.json` ở `<project_root>/` thay vì `data/raw/`, khiến `GET /api/v1/scraper/branch-samples` luôn trả về `[]`. Ngoài ra `data/guardian_internal_sku.csv` (mất số `0` đầu ở 13 mã barcode, VD `L19: 72856176822`), `data/competitor_scraped_data.csv` và 11 file CSV/JSON test trong `backend/data/` vẫn bị track trên Git. | Trái với cấu trúc `data/{raw,processed,metadata}` trong `AGENTS.md:6-9`. |
| **`WP01`** | Khám phá liên kết đối thủ (`link_discovery.py`) | `PARTIAL` | `backend/app/services/link_discovery.py:9-14` (`SEARCH_URL_TEMPLATES`) chỉ định nghĩa **4 kênh** (`Shopee`, `Lazada`, `Pharmacity`, `Hasaki`), trả về `None` (`L28-29`) cho `TikTok Shop` và `GrabMart`. | Tài liệu đặc tả mô tả phủ đủ 6 kênh omnichannel. |
| **`WP02`** | Động cơ thu thập giá đa tầng (`scraper_engine.py`) | `BROKEN` | Có chuỗi fallback Apify (`Shopee`, `Lazada`), Public JSON API (`Hasaki` `L349`, `Pharmacity` `L294`), BrightData/Playwright/Crawl4AI và `simulate_competitor_price` (`L534`). **NHƯNG:** (1) `scraper_engine.py:695,697` truyền **4 tham số** vào `scrape_competitor_prices_for_product_async(db, product_id)` (`L621`, chỉ nhận **2 tham số**) gây **`TypeError`** cho mọi lệnh quét 1 SKU; (2) `COMPETITORS` (`L18`) chỉ quét **4 kênh** (bỏ `TikTok Shop`, `GrabMart`); (3) `mock_scraper.py` là dead code không được gọi. | `KNOWLEDGE_MAP.md:373` đánh dấu `PASSED` do chưa có integration test cho `/scraper/trigger` và `/api/sync-price/{barcode}`. |
| **`WP02`** | Tính toán `CPI`, phát hiện bất thường `>50%`, cảnh báo `±10%` & undercut `>20%` | `DONE` | `cpi_calculator.py:27` (`cpi = guardian_price / avg_price * 100`), `L78-82` (`±10%`), `L116` (`cheaper_ratio > 0.20` -> `High`), `L130-160` (`check_price_anomaly` > `0.50`), `channel_intelligence.py:19-48,84` (SLA `24h`), `data_quality.py:11-80`. | Hoạt động đúng. Lưu ý: `ADR-002:13`, `README.md:92` và `PRICING_AND_ANOMALY_LOGIC.md:11` ghi nhầm hàm lọc `>50%` nằm ở `data_quality.py` (thực tế ở `cpi_calculator.py:130`). |
| **`WP02`** | Đồng bộ cấu hình tập trung (`configs/*.yaml` ↔ `config.py` ↔ `backend/data/config.json`) | `PARTIAL` | `configs/pricing_rules.yaml` và `configs/channels.yaml` **hoàn toàn thụ động (0 lượt đọc trong Python; không cài `PyYAML`)**. `channels.yaml` khai báo 6 kênh & Lazada dùng Playwright, trái ngược `scraper_engine.py:18,82` (4 kênh, Lazada dùng Apify). `routes/pricing.py:93-94` vẫn hardcode `90.0`/`110.0`. | Lệch cam kết "mirrored with `backend/app/config.py`" tại `AGENTS.md:10`. |
| **`WP03`** | Điều phối chu trình 4-Agent (`AgentOrchestrator` & `MarketObserverAgent`) | `BROKEN` | (1) `agent_orchestrator.py:48` gọi `run_market_observer_cycle(...)` **không tồn tại và không được import** -> ném `NameError`, làm mọi tác vụ `POST /api/v1/agent/run` rơi vào `status="Failed"` (`L153-159`); (2) `market_observer_tools.py:14` truyền `progress_callback=` vào `run_scraper_for_all_products(db)` (`scraper_engine.py:728` không nhận tham số này -> `TypeError`); (3) `market_observer_agent.py:124-126` gọi biến `quality` chưa khai báo -> `NameError` làm hỏng `build_alert_decision_context(s)` và `business_kpis.py:20`. | `KNOWLEDGE_MAP.md:375` ghi `Multi-Agent (4 Agents): PASSED` vì `test_live_runtime.py` chỉ test `runtime_support.py` độc lập mà không gọi `run_agentic_optimization_loop()`. |
| **`WP03`** | Chốt chặn biên lợi nhuận `MarginGuardianAgent` & `SupplierNegotiatorAgent` | `PARTIAL` | `margin_guardian_agent.py:91-107,248-273` chạy `StateGraph` của `langgraph`, bảo vệ tuyệt đối sàn `min_margin` (`15%`) và không tự ý ghi đè giá. **Tuy nhiên:** (1) Toàn bộ 4 Agent đều là **rule/template Python thuần 100%** (không gọi LLM OpenAI/Gemini/Groq, không dùng `pgvector`); (2) `backend/data/knowledge/supplier_policies.txt` **không được đọc bởi bất kỳ file code nào**; `supplier_negotiator_tools.py:30-54` hardcode `if/elif` thiếu nhãn `Durex`; (3) `margin_guardian_agent.py:179` cắt 3 từ đầu tên sản phẩm tiếng Việt (`"Kem Chống Nắng"`) làm `brand_name`, khiến tra cứu chính sách nhà cung cấp luôn trượt về nhánh mặc định. | Tài liệu mô tả RAG tra cứu `supplier_policies.txt`, nhưng thực tế file tri thức chưa được nối vào code. |
| **`WP03`** | Quan sát Langfuse (`runtime_support.py` & `scripts/verify_langfuse_tracing.py`) | `PARTIAL` | `runtime_support.py:43-101,271-296` bọc span Langfuse v3 chuẩn xác. `scripts/verify_langfuse_tracing.py:10-11` đọc `.env` gốc đúng sau khi dời sang `scripts/`. **Nhưng** khi chạy thực tế với backend sống, script luôn trả mã lỗi `1` (`Trace URL: None`) do `agent_orchestrator.py:48` sập `NameError` trước khi ghi nhận trace (`agent_runtime.py:95-116`). `requirements.txt:16` ghim `langfuse>=2.0.0` dù code dùng API v3 (`get_client`). | Tuyên bố `100% Traceable` trên badge `README.md:14` hiện bị chặn bởi lỗi crash ở `agent_orchestrator.py:48`. |
| **`WP04`** | Hệ thống 6 FastAPI Routers & cơ chế phê duyệt `HITL` | `PARTIAL` | Đã mount đủ 6 routers tại `main.py:65-70`; luồng `POST /agent/actions/{id}/approve` & `/reject` (`routes/agent.py:164-283`) xử lý chuẩn `Pending` -> `Approved`/`Rejected` và tính lại CPI. **Nhưng** **5 endpoints đang lỗi `BROKEN`**: `/api/v1/agent/run`, `/api/v1/agent/briefing`, `/api/v1/agent/kpis` (`NameError: build_business_kpis` tại `routes/agent.py:312`), `/api/v1/scraper/branch-samples`, `/api/sync-price/{barcode}` (cùng `/scraper/trigger` khi truyền `product_id`). | Chưa có kiểm thử tích hợp cho các route bị gãy sau merge `cfda204f`. |
| **`WP04`** | Bộ kiểm thử tự động `pytest` (`backend/tests/unit` & `integration`) | `PARTIAL` | Thực thi thực tế đạt **`15 passed, 1 failed` (`4.92s`)**; bài fail duy nhất là `test_business_kpis_expose_decision_value_and_coverage` (`NameError: name 'quality' is not defined`). Thiếu hoàn toàn test cho `pricing.py`, `scraper.py`, `sync.py`, `/agent/run`, `/agent/briefing`, `/agent/kpis`. | Khớp chính xác với ghi chú tại `PROJECT_SPECIFICATION.md:219` và `KNOWLEDGE_MAP.md:377`. |
| **`WP04`** | Giao diện React + Vite Mission Control (5 trang) & Production Build | `BROKEN` | `npm.cmd run build` thành công **`0` lỗi (`14.76s`)**. **TUY NHIÊN**, trang chủ `frontend/src/pages/Overview.jsx` bị lỗi **`ReferenceError: businessKpis is not defined`** (`L150,264-283`) và **`ReferenceError: API_ORIGIN is not defined`** (`L79,136`) gây trắng trang khi chạy thực tế! Ngoài ra `frontend/.env:1` đặt sai tên biến `VITE_API_BASE_URL` (code đọc `VITE_API_ORIGIN` tại `api.js:1`), `AgentWorkspace.jsx:450,528` không cho Approve/Reject `SUPPLIER_EMAIL_DRAFT`, và `ProductInsights.jsx:265-271` vẽ thiếu đường biểu đồ kênh `Pharmacity`. | `KNOWLEDGE_MAP.md:376` đánh giá `Mission Control UI: PASSED` vì chỉ dựa trên build tĩnh mà chưa mở kiểm tra runtime sau merge `cfda204f`. |
| **`WP05`** | Hệ thống tài liệu kỹ thuật, `.agent/` Governance & tính toàn vẹn liên kết Markdown | `PARTIAL` | Bộ khung `README.md`, `AGENTS.md`, `.agent/**/*`, `PROJECT_SPECIFICATION.md`, `KNOWLEDGE_MAP.md` đầy đủ, rõ ràng. **Nhưng** phát hiện **`17` liên kết Markdown bị gãy** (`5` link tương đối trong `CODEBASE_DOCUMENTATION.md`, `7` link `file:///c:/Users/ADMIN/...` trong `AGENTS_GUIDE.md`, `5` link `file:///c:/Users/ADMIN/...` trong `QA_GUIDE.md`), `1` comment `<!-- TODO -->` tại `README.md:19`, và một số sai lệch thông số (`DEPLOYMENT_AND_QA.md:8` nói `render.yaml` dùng Postgres trong khi thực tế dùng SQLite). | Cần chuẩn hóa lại các tài liệu cũ trước refactor còn nằm trong `docs/*.md`. |
| **`WP05`** | Bộ 5 ảnh chụp Portfolio bắt buộc trong `assets/` | `BROKEN` | Chỉ có `2/5` file trên đĩa: `architecture_multi_agent.png` (hợp lệ, nhưng đường nét đứt xuyên qua chữ hộp `REJECT`) và `mission_control_overview.png` (**ảnh AI giả lập sai hoàn toàn sản phẩm thật: đơn vị `£`, ngành hàng Electronics, chữ vô nghĩa `"Guoitip il"`**). **Thiếu `3/5` file bắt buộc:** `hitl_agent_workspace.png`, `langfuse_trace_audit.png`, `powerbi_executive_dashboard.png`. Dư file rác ẩn `docs/slide/draw.io/.$AABW26-RHP3.drawio.bkp` trên Git. | Rủi ro mất điểm nghiêm trọng khi chấm giải hoặc công khai GitHub Portfolio. |
| **`WP05`** | Power BI Executive Analytics (`powerbi/`) & Cấu hình triển khai Cloud | `TODO` / `PARTIAL` | `powerbi/` chỉ có `powerbi/README.md` (**0 file `.pbix`/`.pbit`, 0 script xuất dữ liệu**), trong đó `powerbi/README.md:10-36` ghi sai khóa chính `product_id` (thực tế là `id`), sai 4 cột không tồn tại và lỗi công thức DAX với dòng `OUT_OF_STOCK`. `backend/requirements.render.txt` thiếu `psycopg2-binary`, `langgraph`, `langfuse`, `nest-asyncio`. | Badge `README.md:15` ghi `Star Schema Ready`, nhưng chưa có báo cáo Power BI thực thi. |

---

## 3. Phân tích Chi tiết theo Từng Tầng Kiểm toán (6 Tracks)

### Track 1: Git Hygiene, Cấu trúc Worktree & Bảo mật Secret

#### 1.1 Trạng thái Nhánh Git & Lịch sử Commit
Kết quả chạy trực tiếp `git status`, `git branch -a -vv`, `git log -n 5 --oneline --decorate` và `git worktree list`:
- **Working Tree:** Sạch hoàn toàn (`On branch refactor/AABW26-RHP3_guardian-pricing-os`, đồng bộ `origin/refactor/AABW26-RHP3_guardian-pricing-os`). Chỉ có 1 worktree đang hoạt động tại thư mục dự án.
- **Cô lập nhánh (`Branch Isolation`):**
  - Nhánh hiện tại: `refactor/AABW26-RHP3_guardian-pricing-os` (`655cb99b`).
  - Nhánh lưu trữ: `archive/AABW26-RHP3_hackathon-snapshot` (`d14945e4`) và `archive/hackathon-aabw26-mvp` (`cfbaf585`) đã được giữ nguyên làm mốc đối chiếu trước refactor.
  - Nhánh `main` cục bộ (`d14945e4`) đang `ahead 2` so với `origin/main` (`cfda204f`); ngoài ra còn các nhánh phụ `branch_of_Duy`, `branch_of_Duy_v2`, `feature-agent`, `feature-check`, `refactor/guardian-pricing-os`.
- **5 Commit gần nhất trên nhánh hiện tại:**
  ```text
  655cb99b (HEAD -> refactor/AABW26-RHP3_guardian-pricing-os, origin/refactor/AABW26-RHP3_guardian-pricing-os) update readme.md
  8ad9ebe2 update README.READMEmd, add architecture_multi_agent.png PROJECT_SPECIFICATION.md AABW26-RHP3.drawio
  e61db8d8 refactor(workspace): restructure guardian-pricing-os worktree, tiered data, .agent governance, and docs [AABW26-RHP3]
  d14945e4 (origin/archive/AABW26-RHP3_hackathon-snapshot, main, archive/AABW26-RHP3_hackathon-snapshot) Merge branch 'main' of https://github.com/CHIVY2005/P3_TRACK-DETAIL-AND-HOSPILALITY
  cfda204f (origin/main, origin/HEAD) merge: integrate origin/main, prefer local (deploy-backend) code on conflict
  ```
  *(Lưu ý quy chuẩn `AGENTS.md:18`: 2 commit gần nhất `8ad9ebe2` và `655cb99b` chưa tuân thủ định dạng Conventional Commits kèm hậu tố `[AABW26-RHP3]`.)*

#### 1.2 Đối chiếu Cây Thư mục với Kiến trúc Đích
- **Đạt chuẩn (`PASS`):** Đầy đủ 10 phân vùng cấp cao `.agent/`, `configs/`, `backend/`, `frontend/`, `data/{raw,processed,metadata}/`, `scripts/`, `powerbi/`, `assets/`, `docs/`.
- **Tệp rác / Dư thừa đang bị Track trên Git (`PARTIAL` — cần dọn bằng `git rm`):**
  1. `docs/slide/draw.io/.$AABW26-RHP3.drawio.bkp` (`404 B`) — tệp khóa/sao lưu tạm của phần mềm Draw.io bị commit nhầm.
  2. `data/guardian_internal_sku.csv` (`15,940 B`) và `data/competitor_scraped_data.csv` (`100,442 B`) — dữ liệu thô thế hệ cũ nằm ngoài cấu trúc `data/{raw,processed,metadata}/`, không có bất kỳ dòng code nào tham chiếu.
  3. `backend/data/20260709_*.csv`, `backend/data/20260711_*.csv` (9 file CSV dump kiểm thử upload), `backend/data/delivery_test/mock_ingest.{csv,json}`, và `backend/data/apify_fallback_fixture.json` (mồ côi sau khi xóa `apify_client.py`).
  4. `tsconfig.json` ở thư mục gốc (`147 B`) trùng lặp không cần thiết với `frontend/tsconfig.json`.
- **Tệp cục bộ không bị Track nhưng tồn đọng trên ổ đĩa (`Ignored Local Clutter`):**
  - `11` file `*.log` ở thư mục gốc và `backend/` (`backend_boot.out.log` nặng `520 KB`, `backend_uvicorn*.log`, `frontend_*.log`).
  - Thư mục rỗng chỉ chứa `.pyc` cũ `backend/app/services/scrapers/` (tàn dư từ nhánh cũ).

#### 1.3 Kiểm toán `.gitignore` & Rò rỉ Secret trước khi Public GitHub
- **Kiểm tra `.gitignore` (`L1-59`) & `git status --ignored` (`PASS`):**
  - Ba tệp môi trường `.env` (gốc), `backend/.env`, `frontend/.env`, cơ sở dữ liệu `backend/guardian.db` (`5.07 MB`), `*.log`, `node_modules/`, `frontend/dist/`, `__pycache__/` đều nằm trong diện `!!` (được `.gitignore` chặn hoàn toàn).
  - Kiểm tra toàn bộ lịch sử Git (`git log --all --full-history --oneline -- "**/.env" ".env" "*.db"`) xác nhận **chưa từng có commit nào đẩy `.env` hoặc `.db` lên lịch sử Git**.
- **Quét biểu thức chính quy tìm API Key / Token trong toàn bộ `git ls-files` (`PASS`):**
  - Quét các mẫu `sk-*`, `AIza*`, `apify_api_*`, `gsk_*`, `pk-lf-*`, `sk-lf-*`, `postgresql://user:pass@` trên toàn bộ tệp được track chỉ khớp 2 giá trị mẫu vô hại tại `.env.example:39` (`your_apify_api_token_here`) và `docs/QA_GUIDE.md:267` (`apify_api_your_token_value_here`).
- **Khuyến nghị gia cố `.gitignore` (`P2`):** Bổ sung `.env.*` (kèm `!.env.example`) và `*.bkp` / `.$*` để chặn rủi ro lập trình viên tạo `.env.production` hoặc file tạm Draw.io trong tương lai.

---

### Track 2: Backend, Hệ thống 4-Agent & Động cơ Định lượng (`WP01` – `WP03`)

#### 2.1 Tầng Dữ liệu & Nạp danh mục (`WP01`)
1. **Bảo toàn chuỗi `EAN-13` (`PASS`):**
   - `backend/app/db/models.py:9` khai báo `barcode = Column(String(50), unique=True, index=True, nullable=False)`.
   - `backend/app/services/data_ingestion.py:121,157` và `backend/app/services/demo_seed.py:45,61` đọc CSV hoàn toàn bằng thư viện chuẩn `csv.DictReader` và ép `str(value).strip()`, giữ nguyên chữ số `0` ở đầu mã vạch.
   - *(Cảnh báo dữ liệu cũ)*: Tệp dư thừa `data/guardian_internal_sku.csv` có **13 dòng bị mất số `0` đầu** (chỉ còn 11–12 chữ số, ví dụ dòng `19`: `72856176822`, dòng `22`: `499276556405`) — cần xóa tệp legacy này khỏi repo để tránh nhầm lẫn.
2. **Lỗi dữ liệu `0 VND` trong `data/processed/sku_master.csv` & `scripts/generate_mock_data.py` (`BROKEN`):**
   - Tại `scripts/generate_mock_data.py:22`, cấu hình khung giá cho `"Nước Tẩy Trang"` bị viết nhầm đơn vị nghìn đồng: `("Nước Tẩy Trang", 80, 500, ["La Roche-Posay", "Bioderma", "L'Oreal", "Garnier", "CeraVe"])` (trong khi tất cả dòng khác dùng `80000, 500000`).
   - Khi chạy `round(random.randint(min_p, max_p), -3)` tại `generate_mock_data.py:130`, mọi số từ `80` đến `499` bị làm tròn xuống **`0`**! Hệ quả là **9 sản phẩm** trong `data/processed/sku_master.csv` (`id` = `6, 18, 43, 50, 65, 125, 134, 147, 157`) đang có `guardian_price = 0` và `cost_price = 0.0`, đồng thời ghép sai đơn vị dung tích như `"Nước Tẩy Trang CeraVe 120 viên"`.
   - Ngoài ra, `generate_mock_data.py:103,241,246` chỉ gọi `os.makedirs("data", exist_ok=True)` (thiếu `data/processed`) và dùng đường dẫn tương đối theo `CWD`, sẽ lỗi `FileNotFoundError` nếu chạy script từ ngoài thư mục gốc; hàm `seed_database` (`L270-274`) xóa thiếu bảng con `AgentAction`, `AgentTask`, `CompetitorLink`.
3. **Đứt gãy đường dẫn `data/raw/` trong `scraped_samples.py` (`BROKEN`):**
   - `backend/app/services/scraped_samples.py:51,57` vẫn ghép đường dẫn `os.path.join(project_root, "dataset_shopee-scraper_2026-07-06_05-01-14-978.json")` thay vì `os.path.join(project_root, "data", "raw", ...)`. Do dòng `65` bỏ qua âm thầm (`if not os.path.exists(file_path): continue`), API `GET /api/v1/scraper/branch-samples` luôn trả về mảng rỗng `[]`.
4. **Chưa nối `ensure_startup_catalog()` vào `main.py` (`BROKEN`):**
   - Hàm `ensure_startup_catalog(db)` trong `backend/app/services/startup_bootstrap.py:13-50` đã hoàn thiện và có `3/3` unit test riêng, nhưng `backend/app/main.py:73-76` (`on_startup`) không gọi hàm này, khiến DB mới tạo không tự động nạp 200 SKU mặc dù `.env` bật `AUTO_SEED_DEMO=True`.

#### 2.2 Động cơ Thu thập dữ liệu & Định lượng Giá (`WP01` & `WP02`)
1. **Hai lỗi `TypeError` làm sập chức năng Quét giá (`BROKEN`):**
   - **Lỗi 1 (`backend/app/scraper/scraper_engine.py:695,697`):** `scrape_realtime_competitor_prices(db, product_id, force_simulation=False, commit=True)` gọi `scrape_competitor_prices_for_product_async(db, product_id, force_simulation, commit)` với **4 đối số**, trong khi định nghĩa hàm tại `scraper_engine.py:621` chỉ nhận **2 đối số** `(db: Session, product_id: int)`. Mọi lệnh quét đơn lẻ qua `POST /api/v1/scraper/trigger` (có `product_id`) và `POST /api/sync-price/{barcode}` đều sập với `TypeError`!
   - **Lỗi 2 (`backend/app/agents/market_observer/market_observer_tools.py:14`):** `refresh_market_prices` gọi `run_scraper_for_all_products(db, progress_callback=progress_callback)`, nhưng `run_scraper_for_all_products(db: Session)` tại `scraper_engine.py:728` không có tham số `progress_callback`.
2. **Bất đồng bộ Kênh thu thập & Tệp cấu hình YAML (`PARTIAL`):**
   - `configs/pricing_rules.yaml` và `configs/channels.yaml` không được nạp bởi `backend/app/config.py` (`PyYAML` không có trong `requirements.txt`).
   - `configs/channels.yaml` liệt kê **6 kênh active**, nhưng `scraper_engine.py:18`, `channel_intelligence.py:11-16` và `link_discovery.py:9-14` chỉ cấu hình **4 kênh** (`Shopee`, `Lazada`, `Pharmacity`, `Hasaki`), bỏ rơi `TikTok Shop` và `GrabMart` (khiến dữ liệu 2 kênh này trong bản seed bị quá hạn SLA `24h` mà không bao giờ được làm mới).
   - `scraper_engine.py:668` ghi nhận chi phí `scrape_cost = 300.0 VND` cho `Shopee`/`Lazada` ngay cả khi `APIFY_ENABLED=false` và hệ thống chỉ chạy hàm giả lập nội bộ miễn phí `simulate_competitor_price`.
   - `routes/pricing.py:93-94` vẫn hardcode ngưỡng `competitor_index < 90.0` và `> 110.0` thay vì đọc `underprice_threshold` / `overprice_threshold` động từ `get_agent_config()`.
   - Chưa có cơ chế `min_margin` động theo từng ngành hàng (`category`); hiện chỉ áp dụng một mức sàn phẳng toàn cục (`0.15` tại `backend/data/config.json:4`).

#### 2.3 Hệ thống 4-Agent Lai & Khả năng Quan sát Langfuse (`WP03`)
1. **Hai lỗi `NameError` chặn đứng chu trình Multi-Agent (`BROKEN`):**
   - `backend/app/agents/orchestrator/agent_orchestrator.py:48`: Gọi `market_result = run_market_observer_cycle(db, refresh_market_data=refresh_market_data)`. Hàm `run_market_observer_cycle` đã bị mất khỏi `market_observer_agent.py` trong commit merge `cfda204f` và cũng không được import tại `agent_orchestrator.py:7-10`. Khối `except` tại `L153-159` bắt ngoại lệ `NameError`, chuyển mọi `AgentTask` sang `"Failed"` với log `[CRITICAL ERROR] name 'run_market_observer_cycle' is not defined`.
   - `backend/app/agents/market_observer/market_observer_agent.py:124-126`: Hàm `_build_context` trả về `quality["data_quality_pct"]`, `quality["confidence_label"]`, `quality["data_quality_reasons"]` nhưng biến `quality` (cùng lệnh import `assess_product_data_quality` từ `app.services.data_quality`) đã bị xóa mất khi tách hàm ở commit `cfda204f`.
2. **Thực trạng AI/LLM vs. Rule-Based & RAG `supplier_policies.txt` (`PARTIAL`):**
   - Cả 4 Agent (`AgentOrchestrator`, `MarketObserverAgent`, `MarginGuardianAgent`, `SupplierNegotiatorAgent`) hiện vận hành **100% bằng logic tất định và chuỗi f-string mẫu** (không cài đặt hay gọi SDK của OpenAI, Gemini, Groq hay `pgvector`). Riêng `MarginGuardianAgent` (`margin_guardian_agent.py:248-273`) có biên dịch đồ thị trạng thái `StateGraph` của `langgraph` (kèm nhánh dự phòng Python tuần tự tại `L274-282`).
   - Tệp tri thức `backend/data/knowledge/supplier_policies.txt` (chứa 4 chính sách của *La Roche-Posay*, *Bioderma*, *Anessa*, *Durex*) **hoàn toàn không được mở đọc ở bất kỳ đâu**. Thay vào đó, `supplier_negotiator_tools.py:30-54` dùng câu lệnh `if/elif` kiểm tra chuỗi cứng cho 3 hãng đầu (bỏ sót *Durex*) và gán cứng email người nhận `"partner@beautybrands.com"` (`L24`).
   - Nghiêm trọng hơn, `margin_guardian_agent.py:179` trích xuất tên thương hiệu bằng `" ".join(product.name.split()[0:3])`. Với tên sản phẩm tiếng Việt như `"Kem Chống Nắng La Roche-Posay 500ml"`, 3 từ đầu chỉ lấy ra `"Kem Chống Nắng"`, làm mất tên hãng `"La Roche-Posay"`, dẫn tới việc tra cứu chính sách hãng luôn thất bại!
3. **Kiểm chứng `scripts/verify_langfuse_tracing.py`:**
   - Script không dùng `sys.path` để import `app.*` mà gọi HTTP `requests` tới `BACKEND_BASE_URL` (`http://127.0.0.1:8001`). Việc dời script từ `backend/scripts/` ra `scripts/` giúp dòng `ROOT_DIR = Path(__file__).resolve().parents[1]; load_dotenv(ROOT_DIR / ".env")` (`L10-11`) trỏ đúng vào `.env` gốc của dự án.
   - Khi chạy trực tiếp trong môi trường kiểm toán không bật uvicorn nền (và bị chặn socket bởi sandbox), script báo `ConnectionError` tới `127.0.0.1:8001`; và ngay cả khi bật uvicorn sống, script sẽ nhận `Task status: Failed`, `Trace URL: None` (exit code `1`) do lỗi `NameError: run_market_observer_cycle` tại `agent_orchestrator.py:48`.

---

### Track 3: REST API, Giao diện Mission Control & Kiểm thử Tự động (`WP04`)

#### 3.1 Kiểm toán 6 Module FastAPI Routes & Cổng HITL
- **Danh sách Router được mount (`backend/app/main.py:65-70`):**
  - `/api/v1/products`, `/api/v1/pricing`, `/api/v1/alerts`, `/api/v1/scraper`, `/api/v1/agent` và `/api` (`sync.router` mount lệch chuẩn ở `/api/sync-price/{barcode}` thay vì `/api/v1/...`).
- **Tính toàn vẹn cổng `HITL` (`Pending` -> `Approved` / `Rejected`):**
  - Backend (`routes/agent.py:164-283`) kiểm tra chặt `action.status == "Pending"`, chỉ cập nhật `product.guardian_price` khi `action_type == "AUTO_PRICE_MATCH"` được con người bấm `approve`, tự động đóng các `Alert` liên quan, tính lại `CPI` và xóa cache (`response_cache.invalidate_all()`).
- **Tổng hợp 5 API Endpoints đang hỏng (`BROKEN`):**
  1. `POST /api/v1/agent/run` (`agent_orchestrator.py:48` -> `NameError: run_market_observer_cycle`).
  2. `GET /api/v1/agent/briefing` (`market_observer_agent.py:124` -> HTTP 500 `NameError: quality` khi có alert chưa đóng).
  3. `GET /api/v1/agent/kpis` (`routes/agent.py:312` gọi `build_business_kpis(db)` **nhưng quên import hàm này ở đầu file `routes/agent.py`** -> HTTP 500 `NameError: build_business_kpis` trong mọi trường hợp!).
  4. `GET /api/v1/scraper/branch-samples` (`scraped_samples.py:51,57` sai đường dẫn `data/raw/` -> luôn trả `[]`).
  5. `POST /api/sync-price/{barcode}` và `POST /api/v1/scraper/trigger` kèm `product_id` (`scraper_engine.py:695,697` -> HTTP 500 / Background `TypeError`).
- **Các khiếm khuyết phụ ở tầng API (`PARTIAL`):**
  - `POST/PUT/DELETE /api/v1/products` và `POST /api/v1/agent/config`, `bg_scrape_task` quên gọi `response_cache.invalidate_all()`, gây trả dữ liệu cũ trong 20 giây TTL.
  - `GET /api/v1/alerts/` khai báo dấu `/` cuối, trong khi Frontend gọi `/api/v1/alerts` (không có `/`), tạo redirect `307 Temporary Redirect` mỗi 4 giây.
  - `schemas.AgentConfig` (`schemas.py:183-188`) và `ProductBase` (`L63-71`) chưa đặt ràng buộc biên số học (`Field(gt=0, le=1)`).

#### 3.2 Kết quả Chạy Kiểm thử Tự động `pytest` & Quét `symtable`
- **Kết quả quét tĩnh toàn bộ mã Python bằng `symtable`:**
  ```text
  UNDEFINED GLOBAL in backend\app\agents\market_observer\market_observer_agent.py (_build_context): quality
  UNDEFINED GLOBAL in backend\app\agents\orchestrator\agent_orchestrator.py (_run_loop): run_market_observer_cycle
  UNDEFINED GLOBAL in backend\app\routes\agent.py (get_business_kpis): build_business_kpis
  AST/symtable scan complete.
  ```
- **Kết quả chạy `python -m pytest -v --tb=short` trong `backend/`:**
  ```text
  ============================= test session starts =============================
  platform win32 -- Python 3.11.1, pytest-8.3.3, pluggy-1.6.0
  rootdir: F:\JOB\GenAI Fund - HACKATHON\P3_TRACK-DETAIL-AND-HOSPILALITY\backend
  configfile: pytest.ini
  testpaths: tests
  plugins: anyio-4.14.2
  collected 16 items

  tests/integration/test_agent_actions.py::test_approved_price_action_recalculates_cpi PASSED [  6%]
  tests/integration/test_alert_routes.py::test_alert_feed_orders_business_severity PASSED [ 12%]
  tests/integration/test_demo_seed.py::test_demo_seed_proves_top_200_sku_and_six_channel_history PASSED [ 18%]
  tests/integration/test_live_runtime.py::test_live_runtime_tracks_agent_tool_and_audit_timeline PASSED [ 25%]
  tests/integration/test_live_runtime.py::test_live_runtime_marks_previous_agent_completed_on_handoff PASSED [ 31%]
  tests/integration/test_product_routes.py::test_static_seed_route_is_not_captured_as_product_id PASSED [ 37%]
  tests/unit/test_agent_decisions.py::test_agent_uses_clean_latest_market_reference PASSED [ 43%]
  tests/unit/test_business_kpis.py::test_product_quality_score_uses_fresh_valid_and_linked_evidence PASSED [ 50%]
  tests/unit/test_business_kpis.py::test_business_kpis_expose_decision_value_and_coverage FAILED [ 56%]
  tests/unit/test_channel_intelligence.py::test_channel_cpi_uses_latest_clean_price_per_sku PASSED [ 62%]
  tests/unit/test_ingestion_and_mapping.py::test_marketplace_mapper_calculates_effective_price_after_voucher PASSED [ 68%]
  tests/unit/test_ingestion_and_mapping.py::test_invalid_upload_preserves_existing_catalog PASSED [ 75%]
  tests/unit/test_ingestion_and_mapping.py::test_upload_reports_quality_and_parses_vietnamese_thousands PASSED [ 81%]
  tests/unit/test_startup_bootstrap.py::test_startup_bootstrap_seeds_empty_demo_catalog PASSED [ 87%]
  tests/unit/test_startup_bootstrap.py::test_startup_bootstrap_preserves_existing_catalog PASSED [ 93%]
  tests/unit/test_startup_bootstrap.py::test_startup_bootstrap_is_disabled_in_production PASSED [100%]

  ================================== FAILURES ===================================
  ____________ test_business_kpis_expose_decision_value_and_coverage ____________
  tests\unit\test_business_kpis.py:67: in test_business_kpis_expose_decision_value_and_coverage
      kpis = build_business_kpis(db_session)
  app\services\business_kpis.py:20: in build_business_kpis
      context = build_alert_decision_context(db, alert)
  app\agents\market_observer\market_observer_agent.py:25: in build_alert_decision_context
      return _build_context(alert, product, latest_price, get_agent_config())
  app\agents\market_observer\market_observer_agent.py:124: in _build_context
      "data_quality_pct": quality["data_quality_pct"],
  E   NameError: name 'quality' is not defined
  ============================== warnings summary ===============================
  fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  =================== 1 failed, 15 passed, 1 warning in 4.92s ===================
  ```
- **Khoảng trống độ phủ Test (`Coverage Gaps`):** Chưa có bất kỳ test nào cho `routes/pricing.py`, `routes/scraper.py`, `routes/sync.py`, hay các endpoint `/agent/run`, `/agent/briefing`, `/agent/kpis`, `/agent/actions/{id}/reject`; các integration test hiện tại gắn từng router lẻ vào `FastAPI()` tạm thay vì kiểm thử qua `app.main:app`.

#### 3.3 Kiểm toán Frontend Mission Control (`frontend/`) & Kết quả Build Production
- **Kết quả chạy `npm.cmd run build` trong `frontend/` (`PASS` ở bước đóng gói):**
  ```text
  > guardian-pricing-dashboard@1.0.0 build
  > vite build

  vite v4.5.14 building for production...
  transforming...
  ✓ 2108 modules transformed.
  rendering chunks...
  computing gzip size...
  dist/index.html                            0.70 kB │ gzip:   0.36 kB
  dist/assets/index-c52cae37.css            23.93 kB │ gzip:   5.61 kB
  dist/assets/dataCache-142a6f89.js          0.11 kB │ gzip:   0.11 kB
  dist/assets/Visualization-ec16c2ea.js      5.34 kB │ gzip:   1.66 kB
  dist/assets/Configuration-120e62bc.js      5.68 kB │ gzip:   1.96 kB
  dist/assets/index-c1660ef0.js              7.33 kB │ gzip:   2.87 kB
  dist/assets/icons-c5289c3b.js              8.75 kB │ gzip:   3.28 kB
  dist/assets/ProductInsights-9c592a95.js    9.39 kB │ gzip:   3.47 kB
  dist/assets/Overview-045fa2de.js          15.35 kB │ gzip:   4.52 kB
  dist/assets/AgentWorkspace-5be3519d.js    17.86 kB │ gzip:   5.26 kB
  dist/assets/transport-dd76482f.js         45.95 kB │ gzip:  17.75 kB
  dist/assets/react-vendor-8a332d8f.js     141.01 kB │ gzip:  45.32 kB
  dist/assets/charts-f1884446.js           385.51 kB │ gzip: 105.76 kB
  ✓ built in 14.76s
  ```
- **Các lỗi Runtime nghiêm trọng trên Giao diện dù `vite build` thành công (`BROKEN` / `PARTIAL`):**
  1. **Sập trắng trang `Overview.jsx` (`BROKEN`):**
     - `Overview.jsx:55-62` gọi `Promise.all` với **6 request** (gồm `/agent/kpis` ở vị trí thứ 6 và `/agent/briefing` ở vị trí thứ 3 — cả hai đều trả HTTP 500 ở Backend), nhưng chỉ destructure **5 biến** (`[statsRes, alertsRes, briefingRes, actionsRes, channelRes]`) và **không khai báo state `businessKpis`**.
     - Khi vào nhánh `catch` (`Overview.jsx:79` và `L136`), code gọi `${API_ORIGIN}` nhưng `L33` chỉ `import { API_BASE_URL } from '../api.js'` -> ném lỗi **`ReferenceError: API_ORIGIN is not defined`**!
     - Ngay cả khi API trả thành công, dòng `Overview.jsx:150` và `L264-283` truy cập biến `businessKpis` chưa khai báo -> ném lỗi **`ReferenceError: businessKpis is not defined`** làm sập toàn bộ cây React của trang Tổng quan!
  2. **Đứt dây chuyền tải dữ liệu trên `AgentWorkspace.jsx` (`BROKEN`):**
     - `AgentWorkspace.jsx:32-38` gộp `GET /agent/briefing?limit=4` chung `Promise.all` với `/agent/tasks` và `/agent/actions`. Khi `/agent/briefing` lỗi 500, toàn bộ danh sách tác vụ và hàng đợi phê duyệt bị hủy tải theo.
     - `AgentWorkspace.jsx:450` chỉ hiển thị nút `Approve` / `Reject` cho `action.action_type === 'AUTO_PRICE_MATCH'`. Các đề xuất `SUPPLIER_EMAIL_DRAFT` không thể phê duyệt/từ chối trên UI, và nút `"Mark ready"` trong modal email (`L528-531`) chỉ bật `window.alert(...)` chứ không gọi API lưu trạng thái.
  3. **Thiếu kênh & sai lệch hiển thị trên `ProductInsights.jsx` (`PARTIAL`):**
     - `ProductInsights.jsx:265-271` vẽ `<Line>` cho `Guardian`, `Shopee`, `Lazada`, `TikTok Shop`, `GrabMart`, `Hasaki` nhưng **bỏ quên `Pharmacity`** (1 trong 4 kênh thật đang thu thập dữ liệu).
     - `getChartData` (`L341-357`) vẽ cả các điểm dữ liệu `is_suspicious=true` và `OUT_OF_STOCK`, làm méo trục tung biểu đồ.
     - `buildSourceUrl` (`L306-321`) ghi đè toàn bộ URL sản phẩm thật (`priceRow.url`) bằng link tìm kiếm chung.
  4. **Lệch biến môi trường & bộ nhớ đệm Frontend (`PARTIAL`):**
     - `frontend/.env:1` đặt `VITE_API_BASE_URL=http://localhost:8001`, nhưng `frontend/src/api.js:1` chỉ đọc `import.meta.env.VITE_API_ORIGIN || 'http://127.0.0.1:8001'`.
     - `frontend/src/dataCache.js:1-15` không có hàm xóa cache (`clearCache`), khiến dữ liệu cũ vẫn hiển thị khi chuyển tab sau khi upload CSV hoặc approve giá.
     - `frontend/package.json:9` khai báo script `"lint": "eslint ..."` nhưng không cài `eslint` trong `devDependencies`.

---

### Track 4: Tài liệu Kỹ thuật, Toàn vẹn Liên kết, Visual Assets & Power BI (`WP05`)

#### 4.1 Kiểm toán Tính Nhất quán Tài liệu & `17` Liên kết Markdown bị Hỏng
Đã rà soát toàn bộ `24+` tệp Markdown và kiểm chứng `138` liên kết trên đĩa:
- **Các tài liệu đạt độ hoàn thiện tốt:** `README.md`, `AGENTS.md`, bộ `.agent/**/*` và `docs/KNOWLEDGE_MAP.md` (`87/87` link nội bộ và Mermaid `click` trong `KNOWLEDGE_MAP.md` đều hợp lệ 100%).
- **Danh sách `17` Liên kết Hỏng cần sửa ngay (`BROKEN LINKS`):**
  1. **`docs/CODEBASE_DOCUMENTATION.md` (5 liên kết hỏng):** `L239` (`../CODEBASE_GUIDE.md` — đã xóa), `L240` (`../TECHNICAL_EXPLANATION.md` — đã xóa), `L244` (`JUDGE_DEMO_RUNBOOK.md` — đã dời vào `docs/archive/`), `L247` (`TOP5_COMPETITION_STRATEGY.md` — đã dời vào `docs/archive/`), `L248` (`CHANGELOG_UPDATE_2026-07-11.md` — đã dời vào `docs/archive/`).
  2. **`docs/AGENTS_GUIDE.md` (7 liên kết `file:///` hỏng):** Tại các dòng `L30, 41, 51, 64` chứa đường dẫn tuyệt đối tới ổ đĩa máy cá nhân khác (`file:///c:/Users/ADMIN/Desktop/tailieuhoc/STUDYYY/REPO/...`).
  3. **`docs/QA_GUIDE.md` (5 liên kết `file:///` hỏng + sai vị trí file):** Tại các dòng `L65, 149, 152, 239, 264` chứa `file:///c:/Users/ADMIN/...`; trong đó `L152` vẫn nói file `dataset_shopee-scraper_2026-07-06_05-01-14-978.json` nằm ở thư mục gốc (đã chuyển vào `data/raw/`) và `L149` dẫn sai số dòng `scraper_engine.py#L292-L295`.
- **Các điểm mâu thuẫn nội dung giữa Tài liệu và Mã nguồn (`DOC DRIFT`):**
  - `README.md:9`: Link badge GitHub trỏ tới `https://github.com/Duy-DS/guardian-pricing-os` (khác remote hiện tại `CHIVY2005/P3_TRACK-DETAIL-AND-HOSPILALITY`); `README.md:10` chưa mã hóa dấu ngoặc đơn `(Problem%203)` trong URL ảnh Shields.io; `README.md:19` còn comment `<!-- TODO: Bổ sung ảnh... -->` với tên file ảnh lệch chuẩn (`langfuse_trace.png`, `powerbi_dashboard.png`).
  - `docs/PROJECT_SPECIFICATION.md:44`: Sơ đồ cây thư mục ghi nhầm `platform_mappers.py` nằm trong `backend/app/scraper/` (thực tế ở `backend/app/services/platform_mappers.py`).
  - `docs/API_AND_CODEBASE_GUIDE.md:4,10`: Ghi nhầm mọi router đều dưới `/api/v1` và mô tả sai `routes/sync.py` dùng để seed demo (thực tế seed demo ở `routes/products.py:127`).
  - `docs/DEPLOYMENT_AND_QA.md:8`: Khẳng định `render.yaml` cấu hình PostgreSQL với `USE_SQLITE=False`, trái ngược hoàn toàn với `render.yaml:17` (`USE_SQLITE: "true"`).
  - `docs/GOVERNANCE_AND_OBSERVABILITY.md:9`: Ghi nhầm `trace_id` và `trace_url` được lưu vào bảng `AgentTask` (thực tế model `AgentTask` không có 2 cột này, chỉ lưu trong RAM của `runtime_support.py`).
  - `docs/END_TO_END_WORKFLOW.md:50,80-82` & `docs/QA_GUIDE.md:107`: Vẫn nhắc tới kênh `Watsons` và ghi mốc cân bằng `CPI = 1.00` (thực tế code nhân `100`, mốc cân bằng là `100.0`).

#### 4.2 Kiểm toán Trực quan Thư mục `assets/` (5 Ảnh Portfolio Bắt buộc)
Kiểm tra từng tệp trong `assets/` bằng cả danh sách file và đọc thị giác nhị phân:
1. `assets/architecture_multi_agent.png` (`271,739 B`, `image/png`) — **CÓ (`PARTIAL`)**: Sơ đồ kiến trúc 3 pha xuất từ `docs/slide/draw.io/AABW26-RHP3.drawio` rõ nét, đúng luồng, nhưng mũi tên nét đứt màu tím của Langfuse đi xuyên ngang qua dòng chữ `"Keep Current Price"` trong hộp `REJECT`, và hộp Anomaly Filter ghi nhầm module `data_quality.py` thay vì `cpi_calculator.py`.
2. `assets/mission_control_overview.png` (`538,810 B`, thực chất là định dạng `image/jpeg`) — **CÓ NHƯNG KHÔNG HỢP LỆ (`BROKEN`)**: Đây là **ảnh do AI tạo sinh (mockup giả)** mang giao diện neon tối với dòng chữ `"GUARDIAN AI"`, `"Welcome, Alex Carter"`, đơn vị tiền tệ Bảng Anh **`"£42,910 Rev Impact"`**, biểu đồ **`"Price Trend: Global Electronics Market (30 Days)"`** và chữ lỗi AI **`"Guoitip il • £22.95"`** — hoàn toàn không phải giao diện Guardian Pricing OS thực tế!
3. `assets/hitl_agent_workspace.png` — **THIẾU (`MISSING`)**.
4. `assets/langfuse_trace_audit.png` — **THIẾU (`MISSING`)**.
5. `assets/powerbi_executive_dashboard.png` — **THIẾU (`MISSING`)**.

#### 4.3 Kiểm toán `powerbi/`
- Thư mục `powerbi/` hiện **chỉ có duy nhất 1 tệp `powerbi/README.md` (`2,111 B`)**. Chưa có tệp `.pbix` / `.pbit`, chưa có tệp định nghĩa DAX tách rời và chưa có script kết xuất Star Schema trong `scripts/`.
- Rà soát `powerbi/README.md:9-46` phát hiện **4 lỗi thiết kế dữ liệu & DAX**:
  1. Khai báo sai khóa chính của `sku_master` là `product_id` (`L10,14`), trong khi `data/processed/sku_master.csv:1` và bảng `products` (`models.py:8`) dùng cột **`id`**.
  2. Liệt kê 4 cột không hề tồn tại trong `sku_master.csv`: `sku_name`, `brand`, `target_margin_pct`, `min_margin_pct` (`L11`).
  3. Đặt tên bảng DB là `sku_master` và `price_history` thay vì tên bảng ORM thực tế `products` và `competitor_prices`.
  4. Công thức DAX `Omnichannel CPI` (`L21-26`) không nhân `100`, không lọc bỏ dòng `OUT_OF_STOCK` / `is_suspicious = TRUE()`; công thức `Severe Undercut SKUs` (`L29-36`) quên lọc `stock_status <> "OUT_OF_STOCK"` và `NOT(ISBLANK(net_price))` (trong DAX, giá trị rỗng ở dòng hết hàng được quy đổi về `0 < guardian_price * 0.80` -> đếm nhầm mọi dòng hết hàng thành phá giá nghiêm trọng).

---

### Track 5: Rủi ro Vận hành & Mức độ Sẵn sàng Triển khai (`Production & Operational Readiness`)

| Hạng mục Vận hành / Hạ tầng | Phân loại cho Demo / Portfolio | Phân tích Kỹ thuật & Bằng chứng cấu hình |
| :--- | :---: | :--- |
| **1. Tương thích SQLite vs. PostgreSQL (`docker-compose.yml` & `render.yaml`)** | **Cần khắc phục ngay (`MUST HARDEN`)** | - `docker-compose.yml:5` dùng `postgres:15-alpine` (không có `pgvector`) và khai báo `redis:7-alpine` (`L17-24`) hoàn toàn không được sử dụng trong code.<br>- **Bẫy lỗi trên Render:** `render.yaml:9,16` cài `backend/requirements.render.txt` nhưng tệp này **thiếu `psycopg2-binary`, `langgraph`, `langfuse`, `nest-asyncio`**. Nếu đổi `USE_SQLITE=false` theo hướng dẫn ở `render.yaml:16`, ứng dụng sập ngay lúc khởi động với `ModuleNotFoundError: No module named 'psycopg2'`.<br>- **Lỗi khóa chính trên Postgres:** `demo_seed.py:46-47` chèn cứng `id=1..200` mà không gọi `setval('products_id_seq', ...)` trên PostgreSQL, làm lệnh tạo sản phẩm mới `POST /products/` bị lỗi trùng khóa `IntegrityError`.<br>- `config.py:28,73-76` khai báo `SQLITE_DB_PATH` nhưng bỏ qua hoàn toàn biến này, luôn ghi cứng vào `backend/guardian.db`. |
| **2. Trạng thái cục bộ trên RAM (`Process-Local State`) & Ephemeral Disk** | **Chấp nhận được cho Demo 1-worker (`ACCEPTABLE FOR DEMO`, cần ghi rõ giới hạn)** | - `daily_scheduler.py`, `response_cache.py`, `agent_runtime.py`, `runtime_support.py` và `scraper_status` đều lưu trạng thái trên RAM của 1 tiến trình Python duy nhất -> bắt buộc chạy Uvicorn với **1 worker** (`--workers 1`).<br>- Trên gói Render Free (`render.yaml:8`), container tự ngủ sau 15 phút không có truy cập: bộ đếm `86400s` của `daily_scheduler.py:59` bị reset liên tục nên không bao giờ kích hoạt, đồng thời ổ đĩa tạm xóa mất `guardian.db` + `config.json` sau mỗi lần ngủ (và vì `main.py` thiếu `ensure_startup_catalog()`, hệ thống thức dậy với `0 SKU`). |
| **3. Cơ chế chống Bot & Dữ liệu Giả lập của Scraper** | **Cần làm rõ minh bạch (`NEEDS GUARDRAIL`)** | - `Hasaki` và `Pharmacity` dùng JSON API công khai rất ổn định cho demo.<br>- Tuy nhiên, khi bị chặn hoặc tắt `APIFY_ENABLED=false` (mặc định), `scraper_engine.py:534-581` tự động rơi về `simulate_competitor_price` và lưu thẳng vào bảng `competitor_prices` **mà không có cột đánh dấu `is_simulated` / `data_source`**, khiến dữ liệu mô phỏng trộn lẫn với giá thị trường thật.<br>- Trên Linux chạy `uvicorn[standard]` (`uvloop`), lệnh `nest_asyncio.apply()` tại `scraper_engine.py:694,738` sẽ ném `ValueError: Can't patch loop of type uvloop.Loop`. |
| **4. Cấu hình Deploy Frontend (`netlify.toml`, `frontend/vercel.json`) & `start.sh`** | **Cần tinh chỉnh nhỏ (`MINOR FIX`)** | - `netlify.toml` và `frontend/vercel.json` cấu hình SPA redirect đúng, nhưng nếu quên khai báo `VITE_API_ORIGIN` trên Dashboard Cloud, bản build sẽ gọi cứng về `http://127.0.0.1:8001` của trình duyệt người xem (`frontend/src/api.js:1`).<br>- `start.sh:89` dùng `wait -n` (lỗi trên Bash 3.2 mặc định của macOS) và không truyền `VITE_API_ORIGIN="http://127.0.0.1:$BACKEND_PORT"` xuống tiến trình Vite (`start.sh:79-83`). |
| **5. Xác thực API & CORS (`main.py:53-59`)** | **Chấp nhận cho Local Demo, Rủi ro nếu Public API** | - Toàn bộ API (gồm xóa/ghi đè DB `/seed-demo`, `/import-csv` và kích hoạt Apify trả phí `/scraper/trigger`) chưa có API Key / Auth bảo vệ; CORS đang mở `allow_origins=["*"]` kèm `allow_credentials=True`. |

---

### Track 6: Quản trị Hồ sơ Dự án & Nhật ký Thực thi (`Governance & Logs Alignment`)
- Thư mục `.agent/` (`ADR-001`, `ADR-002`, `PYTHON_AND_REACT_STANDARDS.md`, `AABW26_RHP3_SYSTEM_SPEC.md`) được tổ chức gọn gàng, súc tích.
- Tuy nhiên, cả 3 thư mục nhật ký kỹ thuật gồm `docs/reports/`, `docs/dev-logs/`, `docs/bug-fixes/` trước thời điểm kiểm toán này chỉ có tệp mẫu (`TEMPLATE-*.md`), chưa có bảng theo dõi chính thức cho `WP01`–`WP05`. Báo cáo kiểm toán này đóng vai trò mốc cơ sở (`Baseline SSOT`) đầu tiên trong `docs/reports/`.

---

## 4. Backlog Ưu tiên các Hạng mục Chưa hoàn thiện & Đang lỗi (`Prioritized Completion Sprint Backlog`)

### Nhóm `P0 — Critical` (Bắt buộc sửa ngay để hệ thống chạy thông suốt End-to-End & Pass `16/16` Pytest)

1. **`[P0-01]` Khôi phục biến đánh giá chất lượng dữ liệu `quality` trong `MarketObserverAgent`**
   - **Tệp & Dòng:** `backend/app/agents/market_observer/market_observer_agent.py:1-15, 75-127`
   - **Mô tả lỗi:** `_build_context` truy cập `quality["data_quality_pct"]` chưa định nghĩa, làm fail unit test `test_business_kpis.py` và làm sập `GET /api/v1/agent/briefing`, `GET /api/v1/agent/kpis`.
   - **Tiêu chí nghiệm thu (Acceptance Criteria):** Import và tính toán `assess_product_data_quality` (hoặc tính theo batch để không gây N+1 query trong `build_alert_decision_contexts`), truyền `quality` vào `_build_context`; chạy `pytest` đạt `16/16 PASSED`.

2. **`[P0-02]` Khôi phục hàm `run_market_observer_cycle` và kết nối vào `AgentOrchestrator`**
   - **Tệp & Dòng:** `backend/app/agents/market_observer/market_observer_agent.py`, `backend/app/agents/orchestrator/agent_orchestrator.py:7-10, 48`, và `backend/app/agents/market_observer/market_observer_tools.py:14` + `backend/app/scraper/scraper_engine.py:728`
   - **Mô tả lỗi:** `agent_orchestrator.py:48` gọi hàm `run_market_observer_cycle` bị mất sau merge `cfda204f`; đồng thời `refresh_market_prices` truyền `progress_callback` vào `run_scraper_for_all_products(db)` chưa hỗ trợ tham số này.
   - **Tiêu chí nghiệm thu:** Khôi phục `run_market_observer_cycle`, đồng bộ chữ ký `progress_callback` tại `scraper_engine.py:728`; gọi `POST /api/v1/agent/run` hoàn tất với `status == "Completed"` và sinh được `AgentAction` ở trạng thái `"Pending"`.

3. **`[P0-03]` Import `build_business_kpis` trong `routes/agent.py`**
   - **Tệp & Dòng:** `backend/app/routes/agent.py:13-21, 309-312`
   - **Mô tả lỗi:** Endpoint `GET /api/v1/agent/kpis` gọi `build_business_kpis(db)` nhưng thiếu câu lệnh `from app.services.business_kpis import build_business_kpis`.
   - **Tiêu chí nghiệm thu:** `GET /api/v1/agent/kpis` trả HTTP `200 OK` với đầy đủ JSON scorecard thương mại.

4. **`[P0-04]` Sửa lỗi `ReferenceError` làm sập trắng trang `Overview.jsx` & lỗi biến môi trường Frontend**
   - **Tệp & Dòng:** `frontend/src/pages/Overview.jsx:33, 38-79, 136, 150, 264-283` và `frontend/.env:1`
   - **Mô tả lỗi:** Không destructure kết quả thứ 6 (`kpisRes`) từ `Promise.all`, không khai báo `const [businessKpis, setBusinessKpis] = useState(...)`, và thiếu `API_ORIGIN` trong câu lệnh import từ `../api.js`; `frontend/.env` đặt sai tên `VITE_API_BASE_URL` thay vì `VITE_API_ORIGIN`.
   - **Tiêu chí nghiệm thu:** Import `API_ORIGIN`, lưu state & cache `businessKpis` đầy đủ (nên tách `Promise.allSettled` để 1 thẻ lỗi không làm sập toàn trang), đổi `frontend/.env` sang `VITE_API_ORIGIN=http://127.0.0.1:8001`; mở trang chủ hiển thị đầy đủ dữ liệu không có lỗi Console.

5. **`[P0-05]` Sửa lỗi `TypeError` (4 tham số vs. 2 tham số) khi quét giá đơn lẻ trong `scraper_engine.py`**
   - **Tệp & Dòng:** `backend/app/scraper/scraper_engine.py:621, 681-697`
   - **Mô tả lỗi:** `scrape_realtime_competitor_prices` truyền `(db, product_id, force_simulation, commit)` vào `scrape_competitor_prices_for_product_async(db, product_id)`. Ngoài ra tránh gọi `nest_asyncio.apply()` trên `uvloop`.
   - **Tiêu chí nghiệm thu:** Đồng bộ chữ ký hàm `scrape_competitor_prices_for_product_async`; gọi `POST /api/v1/scraper/trigger` với `{"product_id": 1}` và `POST /api/sync-price/{barcode}` trả về `200`/`202` không lỗi.

6. **`[P0-06]` Kết nối lại `ensure_startup_catalog()` vào sự kiện khởi động `backend/app/main.py`**
   - **Tệp & Dòng:** `backend/app/main.py:73-78`
   - **Mô tả lỗi:** `on_startup()` quên gọi `ensure_startup_catalog(db)` và gán `app.state.bootstrap_status`.
   - **Tiêu chí nghiệm thu:** Khi khởi động trên DB trống ở môi trường `development`/`demo` với `AUTO_SEED_DEMO=True`, hệ thống tự động nạp 200 SKU và `GET /` hiển thị `bootstrap.status == "seeded"`.

7. **`[P0-07]` Sửa lỗi 9 SKU giá `0 VND` trong `generate_mock_data.py` & tạo lại `data/processed/sku_master.csv`**
   - **Tệp & Dòng:** `scripts/generate_mock_data.py:22, 103, 130, 241, 246` và `data/processed/sku_master.csv`
   - **Mô tả lỗi:** `"Nước Tẩy Trang"` đặt khung giá `80..500` thay vì `80000..500000`, làm tròn thành `0 VND` cho 9 SKU.
   - **Tiêu chí nghiệm thu:** Sửa biên giá thành `80000, 500000`, dùng đường dẫn tuyệt đối theo `Path(__file__)`, kiểm tra `0` dòng nào trong `sku_master.csv` có `guardian_price <= 0` hoặc `cost_price <= 0`.

8. **`[P0-08]` Thay thế ảnh giả AI `assets/mission_control_overview.png` và bổ sung đủ 5 ảnh chụp thật trong `assets/`**
   - **Tệp & Dòng:** `assets/` và `README.md:17-19`
   - **Mô tả lỗi:** `mission_control_overview.png` là ảnh AI bảng Anh/Electronics; thiếu 3 ảnh `hitl_agent_workspace.png`, `langfuse_trace_audit.png`, `powerbi_executive_dashboard.png`.
   - **Tiêu chí nghiệm thu:** Chụp giao diện thật sau khi sửa xong `P0-01`..`P0-07`, lưu đúng tên chuẩn 5 file PNG trong `assets/`, sửa đường dây đè chữ trong `AABW26-RHP3.drawio` và xóa comment `<!-- TODO -->` tại `README.md:19`.

---

### Nhóm `P1 — Important` (Quan trọng cho Tính Chính xác Nghiệp vụ, Triển khai Cloud & Hồ sơ Đánh giá)

1. **`[P1-01]` Cập nhật đường dẫn `data/raw/` trong `backend/app/services/scraped_samples.py:51,57`**
   - **Tiêu chí nghiệm thu:** Trỏ vào `os.path.join(project_root, "data", "raw", ...)`; `GET /api/v1/scraper/branch-samples` trả về danh sách mẫu Shopee hợp lệ (`len > 0`).
2. **`[P1-02]` Kết nối `backend/data/knowledge/supplier_policies.txt` & sửa lỗi tách tên thương hiệu tiếng Việt**
   - **Tệp & Dòng:** `backend/app/agents/margin_guardian/margin_guardian_agent.py:179`, `backend/app/agents/supplier_negotiator/supplier_negotiator_tools.py:24, 30-54`
   - **Tiêu chí nghiệm thu:** Đọc trực tiếp `supplier_policies.txt` (hỗ trợ đủ cả 4 hãng gồm *Durex*), dò khớp tên thương hiệu trên toàn bộ chuỗi `product.name` thay vì cắt 3 từ đầu, và điền đúng email KAM từng hãng.
3. **`[P1-03]` Hoàn thiện quy trình HITL cho `SUPPLIER_EMAIL_DRAFT` & biểu đồ `Pharmacity` trên Frontend**
   - **Tệp & Dòng:** `frontend/src/pages/AgentWorkspace.jsx:32-38, 450, 526-535`, `frontend/src/pages/ProductInsights.jsx:265-271, 306-357`, `frontend/src/dataCache.js`
   - **Tiêu chí nghiệm thu:** Cho phép `Approve`/`Reject` cả thẻ `SUPPLIER_EMAIL_DRAFT` qua API; thêm `<Line dataKey="Pharmacity" />`, lọc bỏ điểm `is_suspicious` trên biểu đồ giá, giữ nguyên `priceRow.url` thật khi có, và gọi `clearCache()` sau mỗi thao tác ghi dữ liệu.
4. **`[P1-04]` Đồng bộ cấu hình `backend/requirements.render.txt`, `demo_seed.py` (Postgres sequence) & `configs/*.yaml`**
   - **Tệp & Dòng:** `backend/requirements.render.txt`, `backend/requirements.txt:16` (`langfuse>=3.0.0`), `backend/app/services/demo_seed.py:46-55`, `backend/app/config.py:73-76`, `configs/channels.yaml`
   - **Tiêu chí nghiệm thu:** Bổ sung `psycopg2-binary`, `langgraph`, `langfuse>=3.0.0` vào `requirements.render.txt`; reset sequence ID trên PostgreSQL sau khi seed; tôn trọng biến `SQLITE_DB_PATH` trong `config.py`; thống nhất danh sách kênh giữa `channels.yaml` và `scraper_engine.py`, không tính `scrape_cost = 300 VND` khi chạy hàm mô phỏng.
5. **`[P1-05]` Sửa toàn bộ `17` liên kết Markdown hỏng & đồng bộ thông tin sai lệch trong `docs/*.md`**
   - **Tệp & Dòng:** `docs/CODEBASE_DOCUMENTATION.md:239-248`, `docs/AGENTS_GUIDE.md:30-64`, `docs/QA_GUIDE.md:65-264`, `docs/DEPLOYMENT_AND_QA.md:5-8`, `docs/API_AND_CODEBASE_GUIDE.md:4-10`, `docs/GOVERNANCE_AND_OBSERVABILITY.md:9`, `docs/END_TO_END_WORKFLOW.md:50,80-82`, `README.md:9-10`
   - **Tiêu chí nghiệm thu:** Thay toàn bộ `file:///c:/Users/ADMIN/...` bằng đường dẫn tương đối `../backend/...`; cập nhật đường dẫn `docs/archive/...`; chạy script kiểm tra link đạt `0` broken links.
6. **`[P1-06]` Xây dựng gói bàn giao Power BI thực tế & sửa lỗi Schema/DAX trong `powerbi/README.md`**
   - **Tệp & Dòng:** `powerbi/README.md:9-46`, bổ sung `powerbi/guardian_executive_dashboard.pbix` (hoặc `.pbit` + script xuất CSV sạch từ SQLite)
   - **Tiêu chí nghiệm thu:** Sửa khóa liên kết `competitor_mock[product_id]` -> `sku_master[id]`, sửa tên cột thật, nhân `100` cho `Omnichannel CPI` và lọc bỏ `OUT_OF_STOCK` trong DAX; xuất ảnh chụp thật vào `assets/powerbi_executive_dashboard.png`.
7. **`[P1-07]` Bổ sung Integration Tests qua `TestClient(app.main:app)` cho các Route trọng yếu**
   - **Tệp & Dòng:** `backend/tests/integration/`
   - **Tiêu chí nghiệm thu:** Thêm bài test tích hợp bao phủ `POST /api/v1/agent/run`, `GET /api/v1/agent/briefing`, `GET /api/v1/agent/kpis`, `GET /api/v1/pricing/overview`, `POST /api/v1/scraper/trigger` và `GET /api/v1/scraper/branch-samples` để ngăn chặn triệt để hồi quy sau merge.

---

### Nhóm `P2 — Nice-to-Have` (Dọn dẹp Kho mã, Tối ưu Hiệu năng & Chuẩn hóa Trước khi Public Repo)

1. **`[P2-01]` Dọn dẹp các tệp dữ liệu cũ & tệp tạm đang bị Track trên Git (`git rm`)**
   - **Tệp:** `docs/slide/draw.io/.$AABW26-RHP3.drawio.bkp`, `data/guardian_internal_sku.csv`, `data/competitor_scraped_data.csv`, `backend/data/20260709_*.csv`, `backend/data/20260711_*.csv`, `backend/data/delivery_test/`, `backend/data/apify_fallback_fixture.json`, `backend/app/scraper/mock_scraper.py`, `tsconfig.json` (gốc), và sửa 2 URL Pharmacity bị lệch sản phẩm trong `data/processed/five_sku_dataset.json:38,64`.
   - **Tiêu chí nghiệm thu:** Cây thư mục sạch gọn đúng kiến trúc chuẩn, `.gitignore` bổ sung `.$*`, `*.bkp`, `.env.*` (`!.env.example`).
2. **`[P2-02]` Bổ sung `response_cache.invalidate_all()` vào các API ghi & chuẩn hóa đường dẫn `/api/v1/alerts`**
   - **Tệp:** `backend/app/routes/products.py:41-93`, `backend/app/routes/agent.py:293-298`, `backend/app/routes/scraper.py:27-48`, `frontend/src/App.jsx:42`
   - **Tiêu chí nghiệm thu:** Không còn phản hồi `307 Temporary Redirect` khi polling `/alerts`, dữ liệu cập nhật tức thì sau CRUD sản phẩm hoặc đổi ngưỡng `config.json`.
3. **`[P2-03]` Nâng cấp `scripts/test_matching_agent.py` thành bài kiểm thử thực thi hàm `_match_score` thật**
   - **Tệp:** `scripts/test_matching_agent.py:13-64`
   - **Tiêu chí nghiệm thu:** Gọi trực tiếp `app.scraper.scraper_engine._match_score` thay vì in điểm giả lập cứng `0.62` / `0.91`.
4. **`[P2-04]` Hoàn thiện `start.sh` & `.env.example`**
   - **Tệp:** `start.sh:79-90`, `.env.example:1-44`
   - **Tiêu chí nghiệm thu:** Truyền `VITE_API_ORIGIN` theo `BACKEND_PORT` trong `start.sh`, thay `wait -n` để tương thích macOS/Git Bash, và đồng bộ danh sách biến môi trường thực tế vào `.env.example`.

