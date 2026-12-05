# PITCH PART 4 - MISSION CONTROL & HUMAN-IN-THE-LOOP

## 1. Tong quan Trai nghiem Nguoi dung (UI Value Proposition)

Frontend hien tai duoc to chuc thanh mot command center 5 man hinh trong [frontend/src/App.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/App.jsx:12): `Mission Control`, `SKU Insights`, `Agent Workspace`, `Visualization`, `Operations Config`. Thay vi Category Manager phai mo Excel va doc tay tung SKU moi sang, giao dien nay tap trung hoa cac KPI omnicommerce, queue canh bao, bang gia net cua doi thu, action queue cho AI va cac nut tac nghiep thoi gian thuc tren cung mot shell van hanh.

App shell con poll trang thai he thong 4 giay/lần qua `GET /scraper/status`, `GET /agent/tasks?limit=1`, `GET /alerts` de hien `Scraper Running/Idle`, `Agent Thinking/Ready` va so alert dang mo tai [frontend/src/App.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/App.jsx:37). Ve mat UX, day la lop "command center pulse" giup quan ly nhin thay ngay he thong dang quet gia, agent dang suy nghi hay da san sang.

## 2. Chi tiet Tinh nang Demo An Diem (Interactive Demo Highlights)

### Overview / Mission Control

File chinh la [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:1). Man hinh nay goi 5 API song song:

- `GET /pricing/overview`
- `GET /alerts`
- `GET /agent/briefing?limit=5`
- `GET /agent/actions?limit=5`
- `GET /pricing/channel-index`

tham chieu tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:47).

KPI lon tren hero band va signal strip dang lay tu cac truong payload sau:

- `summary.monitored_sku`, `summary.target_sku`, `summary.target_coverage_pct`
- `summary.overall_cpi` va fallback `stats.average_cpi`
- `summary.automated_observation_coverage_pct`
- `summary.channels_with_data`
- `summary.fresh_observation_pct`, `summary.fresh_sku`
- `summary.valid_observation_pct`
- `summary.promotion_observations`
- `summary.pricing_opportunities`
- `summary.latest_observation_age_hours`

tham chieu tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:153) va backend payload tai [backend/app/routes/pricing.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/pricing.py:12).

Luu y audit quan trong:

- KPI `CPI toan san` tren UI dang dung `summary.overall_cpi`, neu khong co moi fallback ve `stats.average_cpi`, tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:160).
- So `SKU bi ep gia` / `underpriced_sku` co ton tai trong payload `GET /pricing/overview` tai [backend/app/routes/pricing.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/pricing.py:63), nhung **Overview hien tai khong render KPI nay thanh card rieng**.

Man hinh nay cung co 2 nut demo quan trong se bam duoc trong 60 giay:

- `Refresh channels` -> goi `POST /scraper/trigger`
- `Run pricing agent` -> goi `POST /agent/run`

tham chieu tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:78) va [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:90).

Chart CPI theo kenh trong Overview duoc ve bang `recharts` `ResponsiveContainer + BarChart` tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:251). Mau cot duoc doi theo `position` cua tung kenh (`guardian_premium`, `guardian_value`, `parity`), khong phai hardcode so lieu.

### SKU Insights

File chinh la [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:1). Day la man hinh dung de demo "drill-down tung barcode".

Nó lay du lieu theo 2 lop:

- `GET /pricing/cpi-index` de lay danh sach SKU, `competitor_index`, `active_alerts`, `recommendation`
- `GET /products/{id}` de lay `competitor_prices` day du cho SKU dang chon

tham chieu tai [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:21) va [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:42).

Bang "Competitor net-price table" tren UI dang doc truc tiep cac truong:

- `raw_price`
- `discount`
- `voucher_details`
- `promo_mechanics`
- `net_price`
- `stock_status`
- `is_suspicious`

tu `productDetail.competitor_prices`, va gom theo latest row moi kenh qua `getLatestCompetitorRows()` tai [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:365).

Bieu do lich su gia dung `recharts` `ResponsiveContainer + LineChart + Line` tai [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:250). Du lieu chart duoc tao boi `getChartData(productDetail, historyRange)` tai [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:323), hien duong:

- `Guardian`
- `Shopee`
- `Lazada`
- `TikTok Shop`
- `GrabMart`
- `Hasaki`

Noi dung demo an diem o man hinh nay la range toggle `1 / 3 / 7 ngay` va line chart Net Price.

### Agent Workspace

File chinh la [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:1). Day la man hinh Human-in-the-loop trung tam.

No goi cac API:

- `GET /agent/tasks?limit=10`
- `GET /agent/actions?limit=50`
- `GET /agent/briefing?limit=4`
- `GET /agent/runtime-status`
- `GET /agent/config`

tham chieu tai [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:24).

Nut demo thoi gian thuc tren man hinh nay:

- `Run autonomous agent` -> `POST /agent/run`
- `Approve` -> `POST /agent/actions/{actionId}/approve`
- `Reject` -> `POST /agent/actions/{actionId}/reject`

tham chieu tai [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:94), [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:122), [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:132).

`MarginExplainer` trong cung file la component trinh dien cuc ky hop demo: no giai thich tai sao action la `match` hay `negotiate` bang 3 thanh margin:

- `current_margin_pct`
- `floorPct`
- `margin_if_matched_pct`

tham chieu tai [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:383).

### Visualization

File la [frontend/src/pages/Visualization.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Visualization.jsx:1). No dung `GET /pricing/visualization` va ve 2 `BarChart` bang `recharts` tai [frontend/src/pages/Visualization.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Visualization.jsx:31), [frontend/src/pages/Visualization.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Visualization.jsx:83), [frontend/src/pages/Visualization.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Visualization.jsx:116).

No phu hop de chot demo bang goc "chi phi scraping va economics", nhung khong phai noi xay ra HITL.

## 3. Co che La chan Phe duyet (HITL Technical Evidence)

Bang chung ro nhat o phia frontend la action queue trong [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:250). UI chi render nut `Approve` / `Reject` khi:

- `action.status === 'Pending'`
- `action.action_type === 'AUTO_PRICE_MATCH'`

tham chieu tai [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:289).

Khi nguoi dung bam:

- `Approve` -> frontend goi `POST /api/v1/agent/actions/{actionId}/approve`
- `Reject` -> frontend goi `POST /api/v1/agent/actions/{actionId}/reject`

tai [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:124) va [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:134).

Backend xac nhan co che HITL nay nhu sau:

- Route approve nam o [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:158).
- Neu action la `AUTO_PRICE_MATCH`, backend moi parse `action.data`, lay `new_price`, cap nhat `Product.guardian_price`, resolve alert va `calculate_cpi_for_product()` lai tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:179).
- Neu nguoi dung `Reject`, backend chi danh dau action `Rejected`, resolve alert va khong sua gia tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:226).

Nghia la AI khong the tu y ghi de gia moi chi bang mot response. Frontend chi hien de xuat trong queue, va backend chi commit gia moi sau lenh phe duyet cua con nguoi.

## 4. Nut "Sync Now" / Kich hoat Live Real-time

Frontend hien tai **co nut quet live theo danh sach**, nhung **khong co nut sync theo tung barcode/SKU**:

- Co nut `Refresh channels` trong Overview -> goi `POST /scraper/trigger` de chay background scrape all SKU hoac theo payload mac dinh tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:78) va [backend/app/routes/scraper.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/scraper.py:44).
- Co nut `Run autonomous agent` trong Agent Workspace -> goi `POST /agent/run`, tuy day la quy trinh suy luan va tao action, khong phai nut sync per barcode tai [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:94).
- Backend co san `POST /api/sync-price/{barcode}?platform=Hasaki` tai [backend/app/routes/sync.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/sync.py:19), nhung frontend **chua co component nao goi endpoint nay**.

Noi cach khac, trong demo hien tai co "scan all channels now", chua co "sync this exact SKU now" tren giao dien.

## 5. Gaps & Fixmes tren UI

### Cac cho chua hoan thien

- Khong thay component dashboard nao hardcode dataset KPI chinh; cac man hinh core deu dang goi API that. Tuy nhien, trong [frontend/src/pages/AgentWorkspace.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/AgentWorkspace.jsx:368), nut `Mark ready` trong email modal **chi `alert()` va dong modal**, khong goi backend de doi state.
- [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:304) hardcode `SEARCH_TEMPLATES` cho cac platform va uu tien mo search URL theo `productName`, khong phai luon mo `storedUrl` tu backend.
- [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:118) co chuoi fallback `No autonomous run yet...` cho audit trail; day la static copy, khong phai mock data nghiep vu.

### Loading / Error handling khi scraper chay ngam

- App shell co poll `GET /scraper/status` va render `Running/Idle` trong sidebar tai [frontend/src/App.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/App.jsx:37).
- Overview co state `triggeringScrape` de doi text nut thanh `Scanning channels...` trong luc bam nut tai [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:78).
- Visualization, Overview, ProductInsights, Configuration deu co loading state co ban (`Loading...`, `Importing...`, `Saving...`, `Reloading demo...`) tai [frontend/src/pages/Visualization.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Visualization.jsx:103), [frontend/src/pages/Overview.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Overview.jsx:114), [frontend/src/pages/ProductInsights.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/ProductInsights.jsx:91), [frontend/src/pages/Configuration.jsx](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/frontend/src/pages/Configuration.jsx:175).

Nhung cac khoang trong UX van ro:

- UI khong render `scraper_status.last_error` tu backend thanh banner loi cho nguoi van hanh, du backend co field nay trong [backend/app/routes/scraper.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/scraper.py:14).
- Khong co progress bar / count-down / live progress chi tiet cho background scraper; chi co Running/Idle va nut spinner.
- Phan lon loi frontend hien dang xu ly bang `alert(...)` hoac `console.error(...)`, chua co toast/error surface theo kieu enterprise-grade.

## 6. Ket luan demo

Neu can demo trong 60 giay theo flow an diem nhat:

1. Vao `Mission Control` va bam `Refresh channels`.
2. Chi vao KPI `Omnichannel CPI`, `Automated coverage`, chart `Competitor pricing index by channel`, va feed `Promotion intelligence`.
3. Chuyen sang `SKU Insights` de mo line chart Recharts lich su `Net Price`.
4. Chuyen sang `Agent Workspace`, bam `Run autonomous agent`, mo `MarginExplainer`, roi bam `Approve` hoac `Reject` tren `AUTO_PRICE_MATCH`.

Doan cuoi nay la bang chung UX va ky thuat ro nhat rang GUARDIAN khong de AI tu y pha margin: AI chi de xuat, giao dien co lap de xuat trong action queue, va chi con nguoi moi co quyen day thay doi xuong backend.
