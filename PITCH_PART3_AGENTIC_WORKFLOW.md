# PITCH PART 3 - AGENTIC WORKFLOW

## 1. Ban chat Agentic (Core Agentic Value)

He thong GUARDIAN khong ra quyet dinh bang mot prompt don le, ma tu dong di qua chuoi buoc: refresh gia thi truong, loc du lieu sach, xep hang alert, tinh bien loi nhuan neu match gia, tao hanh dong va dung lai cho con nguoi phe duyet. Gia tri agentic cot loi nam o cho moi quyet dinh deu duoc re-rank theo muc do nghiem trong, rang buoc boi `cost_price` va `min_margin`, roi moi sinh ra `AUTO_PRICE_MATCH` hoac `SUPPLIER_EMAIL_DRAFT`.

## 2. Chi tiet Quy trinh 4 Buoc (The 4-Agent Execution Cycle)

### Buoc 1 (Market Observer)

Vai tro `Market Observer` duoc hien thuc boi `build_alert_decision_context()` va `build_alert_decision_contexts()` trong [backend/app/agents/market_observer/market_observer_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/market_observer/market_observer_agent.py:16). Agent nay khong goi LLM; no doc `Alert`, preload latest observations, loc cac ban ghi gia sach va xay `decision context` gom `guardian_price`, `cost_price`, `competitor_price`, `price_gap_pct`, `margin_if_matched_pct`, `strategy`, `recommended_action`.

Co che phat hien lech gia nam o 2 tang:

- `is_clean_price()` trong [backend/app/agents/market_observer/market_observer_tools.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/market_observer/market_observer_tools.py:14) loai bo gia `None`, `<= 0`, `is_suspicious=True`, `OUT_OF_STOCK`.
- `select_reference_price()` trong [backend/app/agents/market_observer/market_observer_tools.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/market_observer/market_observer_tools.py:29) chon doi thu tham chieu phu hop nhat cho tung loai alert, thay vi lay ban ghi cuoi cung mot cach mu quang.

Ngoai ra, trong vong dieu phoi tong, `refresh_market_prices()` cua Market Observer goi `run_scraper_for_all_products()` de cap nhat gia moi truoc khi ly giai alert tai [backend/app/agents/market_observer/market_observer_tools.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/market_observer/market_observer_tools.py:10) va [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:43).

### Buoc 2 (Margin Guardian)

`Margin Guardian` la lop safety gate quan trong nhat. No tinh margin hien tai, margin neu match gia doi thu va khoang cach gia trong `compute_margin_scenarios()` tai [backend/app/agents/margin_guardian/margin_guardian_tools.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_tools.py:4), voi cong thuc:

- `current_margin = (guardian_price - cost_price) / guardian_price`
- `margin_if_matched = (competitor_price - cost_price) / competitor_price`

Sau do `determine_strategy()` trong [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:75) so sanh `target_margin` voi `min_margin` tu `get_agent_config()` tai [backend/app/config.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/config.py:99):

- neu `target_margin >= min_margin_pct` thi `strategy = "match"`
- neu thap hon nguong an toan thi `strategy = "negotiate"`

Doan code nay la chot chan truc tiep ngan he thong tu dong giam gia xuong muc lam vo bien loi nhuan. Minh chung ro nhat la nhan xet trong `Market Observer` va `Margin Guardian` deu ghi thang vao rationale rang matching se bi chan neu margin sau match thap hon floor tai [backend/app/agents/market_observer/market_observer_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/market_observer/market_observer_agent.py:96) va [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:81).

### Buoc 3 (Decision Maker)

Trong code hien tai **khong co mot agent ten `Decision Maker` rieng**. Vai tro nay duoc chia cho 2 thanh phan:

- `run_agentic_optimization_loop()` trong [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:13) lam bo dieu phoi tong, chay `Perceive -> Reason -> Act`.
- node `determine_strategy()` trong `Margin Guardian` chot quyet dinh cuoi cung la `match` hay `negotiate` tai [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:75).

Ve toi uu `Net Price`, khi quyet dinh la `match`, system goi `propose_price_match()` qua tool `adjust_system_price` de tao de xuat `new_price = competitor_price` trong [backend/app/agents/margin_guardian/margin_guardian_tools.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_tools.py:20) va [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:95). He thong khong tu dong patch gia len DB ngay lap tuc; no chi sinh action `AUTO_PRICE_MATCH` dang `Pending`.

### Buoc 4 (Supplier Negotiator)

Neu `Margin Guardian` thay matching se vi pham floor margin, graph re nhanh sang `draft_supplier_negotiation()` tai [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:223).

`Supplier Negotiator` su dung 2 tool rule-based:

- `query_supplier_policy` -> goi `lookup_supplier_policy(state)`
- `generate_supplier_negotiation_draft` -> goi `generate_supplier_email(state)`

tham chieu tai [backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py:7).

Email / kich ban dam phan nam trong [backend/app/agents/supplier_negotiator/supplier_negotiator_tools.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/supplier_negotiator/supplier_negotiator_tools.py:12). Dau vao thuc te cua no la:

- `product_id`
- `competitor_name`
- `competitor_price`
- `cost_price`
- `brand_name`
- `negotiation_context`

va no tra ve `recipient`, `subject`, `body`, sau do dong goi thanh action `SUPPLIER_EMAIL_DRAFT`.

## 3. Co che Kiem soat Kiem toan (Human-In-The-Loop & Verification)

### Mo hinh dieu phoi thuc te

He thong dang dung **hybrid orchestration**:

- o tang tong the la **sequential flow** trong `run_agentic_optimization_loop()`:
  - `[Perceive]` refresh market prices
  - `[Reason]` doc unresolved alerts, rank va chon SKU uu tien
  - `[Act]` goi `run_margin_guardian_for_alert()` va tao `AgentAction`
  - ghi logs, update `AgentTask`, commit DB

  tham chieu tai [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:43).

- o tang tactical cua tung alert la **state graph LangGraph** trong `_execute_margin_guardian_graph()`:
  - `margin_analysis`
  - `determine_strategy`
  - re nhanh co dieu kien den `apply_auto_match` hoac `supplier_negotiation`

  tham chieu tai [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:211).

Neu `LangGraph` khong san sang, code co fallback sang chuoi goi ham tuan tu tuong duong, nen day van la multi-step execution engine chu khong phai mot API wrapper don gian tai [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:239).

### Tool calling va ghi nhat ky thuc thi

Tat ca tool call cua agent deu di qua `run_agent_tool()` trong [backend/app/agents/shared/runtime_support.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/shared/runtime_support.py:101). Ham nay:

- ghi log bat dau tool
- bao quanh tool bang Langfuse observation neu co credentials
- append `tool_events` vao state
- luu `input` va `output` cua moi tool

Nghia la he thong co vong **Perceive -> Reason -> Act -> Verify/Trace** ro rang, vi tung tool va tung step deu co log, event va task state, thay vi mot prompt duy nhat tra ve dap an.

Bo tool dang ton tai trong workflow:

- `compute_margin_scenarios`
- `adjust_system_price`
- `query_supplier_policy`
- `generate_supplier_negotiation_draft`

duoc goi lan luot tu [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:41) va [backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/supplier_negotiator/supplier_negotiator_agent.py:7).

### Human-in-the-loop va Approval/Reject

Co che human-in-the-loop nam rat ro trong `backend/app/routes/agent.py`:

- `POST /api/v1/agent/run` chi queue `AgentTask`, khong tu dong sua gia ngay tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:29).
- `run_agentic_optimization_loop()` chi tao `AgentAction` voi `status="Pending"` tai [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:95).
- `POST /api/v1/agent/actions/{action_id}/approve` moi la noi thuc su cap nhat `Product.guardian_price = new_price`, resolve alert va recalculate CPI tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:158).
- `POST /api/v1/agent/actions/{action_id}/reject` danh dau action bi tu choi va dismiss alert tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:226).

Day la minh chung manh nhat cho phan audit: he thong hien tai **khong dong bo len gia moi chi vi agent nghi rang nen lam the**; no bat buoc di qua lop xep hang, tao action, pending state, approve/reject va verification lai CPI sau khi ap dung.

## 4. Minh chung "Khong phai Wrapper API"

Neu can chi ra bang code rang day la quy trinh agent phuc tap nhieu buoc, cac diem manh nhat la:

- `run_agentic_optimization_loop()` co cac moc log `[Perceive]`, `[Reason]`, `[Act Complete]` va cap nhat `AgentTask.logs` lien tuc, tai [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:43).
- `_select_priority_alerts()` rank alert theo `severity`, `price_gap_pct`, `margin_if_matched_pct`, nghia la co planning va prioritization, tai [backend/app/agents/orchestrator/agent_orchestrator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/orchestrator/agent_orchestrator.py:142).
- `AgentState` giu trang thai chay xuyen suot giua cac node, bao gom `strategy`, `decision_reason`, `tool_events`, `actions_created`, tai [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:20).
- `run_agent_tool()` luu trace input/output cua tung tool, nghia la he thong co execution memory o cap do workflow, tai [backend/app/agents/shared/runtime_support.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/shared/runtime_support.py:81).
- approval route chi ap dung gia moi sau khi con nguoi chap thuan, roi verify lai bang `calculate_cpi_for_product()`, tai [backend/app/routes/agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/routes/agent.py:179).

Luu y quan trong de tranh hallucination trong Demo Day:

- He thong co `LangGraph` cho `Margin Guardian`, nhung khong co mot `Decision Maker` module rieng.
- Hien tai khong thay chuoi goi OpenAI/LLM production de sinh phan suy luan kinh doanh; `Supplier Negotiator` va cac quyet dinh chinh dang la **rule-based + tool-based + traced execution**.
- `custom_instruction` tu config co duoc noi vao `reason`, nhung khong co bang chung no duoc gui vao mot LLM completion API trong codebase hien tai, tham chieu [backend/app/config.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/config.py:99) va [backend/app/agents/margin_guardian/margin_guardian_agent.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/agents/margin_guardian/margin_guardian_agent.py:79).
