# PITCH FINAL - IMPACT & DELIVERY

## 1. Kich ban Pitching 5 phut (Full Script)

### 0:00 - 0:40 | Identity & Hook

"Xin chao Ban Giam Khao, chung toi la doi xay dung **GUARDIAN Pricing Platform** - mot he thong Agentic AI giup Category Manager cua Guardian theo doi, so sanh va ra quyet dinh gia ban da kenh nhanh hon, an toan hon va co kiem soat hon.

GUARDIAN duoc thiet ke cho bai toan rat thuc te: moi sang, doi commercial phai nhin gia doi thu tren nhieu san, nhieu SKU, nhieu co che voucher, flash sale, combo, roi moi dua ra quyet dinh co nen match gia hay bao ve bien loi nhuan.

Loi hua gia tri cua chung toi la rat ro: **bien mot quy trinh doc Excel 2 tieng moi sang thanh mot command center co the hanh dong trong vai phut, voi AI tu dong de xuat nhung con nguoi van giu quyen phe duyet cuoi cung**."

[Show man hinh Mission Control]

### 0:40 - 1:20 | Problem Insight

"Van de o day khong chi la nhieu du lieu. Van de la **du lieu gia ban tren thi truong khong con la gia niem yet that**.

Trong codebase demo hien tai, he thong dang theo doi **200 SKU**, **6 kenh doi thu**, **1.200 competitor links** va **8.400 diem lich su gia**. Nghia la neu lam thu cong, doi commercial phai doc mot ma tran 8.400 bien dong gia va khuyen mai de hieu thi truong dang thuc su dien ra nhu the nao.

Va dieu nguy hiem nhat la doi thu khong chi giam gia theo cach lo lieu. Ho co the an gia that sau voucher, flash sale, combo, thieu hang, hoac du lieu nhieu. Neu chi nhin gia tai mot thoi diem, con nguoi se ra quyet dinh sai rat nhanh.

Vi vay, bai toan cua Guardian khong phai la 'nhin gia doi thu'. Bai toan la **tim ra gia thuc chien de co the hanh dong dung luc**."

[Chi vao KPI coverage, CPI va promotion intelligence]

### 1:20 - 2:20 | Agentic Workflow

"Day la luc phan agentic tao ra khac biet.

GUARDIAN khong phai mot chatbot nhan prompt roi tra ket qua. He thong chay qua mot vong 4 buoc rat ro: **Perceive -> Reason -> Act -> Verify**.

Buoc 1 la **Market Observer**. Agent nay refresh gia thi truong, loc bo record het hang, record nghi nhieu, va chon ra gia tham chieu sach nhat cho tung alert.

Buoc 2 la **Margin Guardian**. Day la safety gate quan trong nhat. He thong tinh margin hien tai, margin neu match gia doi thu, roi so sanh voi `min_margin`. Neu match gia ma lam bien loi nhuan roi duoi nguong an toan, he thong chan lai.

Buoc 3 la **Decision Maker** trong logic thuc te - duoc hien thuc boi orchestrator va node `determine_strategy`. Neu van an toan, he thong sinh de xuat `AUTO_PRICE_MATCH`. Neu khong an toan, he thong khong co gang giam gia bang moi cach.

Buoc 4 la **Supplier Negotiator**. Khi khong the giam them ma van muon bao ve thi phan, he thong tu dong sinh ra mot draft dam phan voi nha cung cap de xin co che cost protection.

Diem hay nhat la: moi buoc deu co state, tool event, action queue va log. Nghia la chung toi khong chi co AI 'noi'. Chung toi co AI **thuc su lap ke hoach, chon cong cu, tao hanh dong va de lai dau vet kiem toan**."

[Chuyen sang Agent Workspace]
[Chi vao reasoning cards va MarginExplainer]

### 2:20 - 3:05 | Credibility & Control

"De demo live duoc, he thong phai vua thong minh vua bat bai.

Ve ky thuat, backend dang dung FastAPI, SQLite/Postgres-compatible schema, va mot hybrid scraper pipeline. Du lieu vao duoc normalize, barcode duoc giu dang chuoi de tranh vo ma SKU, gia tho duoc lam sach truoc khi tinh toan.

Ve thu thap gia, he thong dinh tuyen linh hoat: marketplace thi qua Apify, website kho thi qua Bright Data hoac Playwright, Pharmacity thi qua public API, va neu tat ca that bai thi van co simulator deterministic de pipeline khong chet trong demo.

Nhung quan trong hon ca 'co scrape duoc hay khong' la **co kiem soat duoc AI hay khong**.

Trong GUARDIAN, AI khong bao gio tu y ghi de gia moi. No chi tao `AgentAction` o trang thai `Pending`. Chi khi con nguoi bam `Approve`, backend moi cap nhat `guardian_price` va tinh lai CPI. Day la Human-in-the-loop that su, khong phai mot dong chu tren slide."

[Chi vao action queue Pending]

### 3:05 - 3:50 | Impact & ROI

"Tac dong kinh doanh cua GUARDIAN duoc nhin thay theo 3 lop.

Thu nhat la **nang suat**. Neu hom nay team phai mat khoang 2 tieng moi sang de doc file va doi chieu tay, command center nay co the cat giam hon **90% thoi gian xu ly thu cong**, dua quy trinh xuong muc phut thay vi gio.

Thu hai la **toc do phan ung**. Khi CPI lech qua nguong 10%, he thong tao alert ngay. Khi doi thu undercut tren 20%, he thong day len muc nghiem trong cao. Nghia la Guardian khong doi den luc doanh so giam moi phan ung.

Thu ba la **bien loi nhuan**. He thong khong co gang match gia bang moi gia. No tinh truoc margin sau hanh dong. Dieu do giup giam rui ro AI tu huy margin, dong thoi tao co so de dam phan nguoc voi nha cung cap thay vi chi giam gia thuan tuy.

Neu nhin duoi goc do, ROI cua chung toi khong chi la tiet kiem cong. ROI la **ra quyet dinh nhanh hon, dung hon va an toan hon tren quy mo 200 SKU da kenh**."

### 3:50 - 4:50 | Demo & Close

"Bay gio, cho phep chung toi demo trong 60 giay.

[Bam `Refresh channels` tren Mission Control]
He thong kich hoat quet gia doi thu ngay lap tuc.

[Chi vao CPI by channel va Promotion intelligence]
Day la buc tranh thi truong sau khi da loai bo gia nhieu va tinh theo net price that.

[Chuyen sang SKU Insights]
O day, chung ta thay bieu do lich su Net Price theo tung kenh, khong chi mot muc gia tinh.

[Chuyen sang Agent Workspace]
Bay gio bam `Run autonomous agent`.

[Chi vao reasoning card]
He thong da phan tich: doi thu nao dang re hon, neu match gia thi margin con bao nhieu, va vi sao nen `match` hay `negotiate`.

[Bam `Approve` hoac `Reject` tren action Pending]
Va day la diem chung toi muon Ban Giam Khao nhin thay ro nhat: AI de xuat, nhung con nguoi phe duyet. Chung toi khong tu dong pha gia. Chung toi tu dong hoa quy trinh ra quyet dinh co kiem soat.

GUARDIAN khong chi la mot dashboard. Day la mot **commercial command center co tri tue, co ky luat va co trach nhiem**.

Xin cam on."

## 2. Tai lieu Minh chung Tac dong (The Impact Case)

### So lieu code-backed co the dua len slide

- Quy mo demo hien tai: `200 SKU`
- So kenh doi thu co trong seed/test: `6 kenh`
- So `competitor_links`: `1.200`
- So diem lich su gia: `8.400`
- So snapshot thoi gian trong dataset demo: `7`
- Nguong canh bao CPI: `+/-10%`
- Nguong `Competitor Undercutting` severity cao: `>20%`
- Freshness SLA duoc theo doi: `24 gio`

### Tac dong van hanh de de xuat trong pitch

- Giam hon `90%` thoi gian theo doi gia thu cong moi sang.
  - Gia dinh thuyet trinh: tu `2 gio/ngay` xuong `10-15 phut/ngay` cho 1 Category Manager.
- Tang toc do phan ung tu thi truong.
  - Tu phan ung theo chu ky thu cong sang phat hien alert gan real-time moi lan scraper/agent chay.
- Giam rui ro giam gia sai.
  - Moi de xuat giam gia deu bi chan boi `cost_price` va `min_margin` truoc khi ra action queue.
- Tang kha nang dam phan voi nha cung cap.
  - Khong chi `match gia`, he thong con sinh `SUPPLIER_EMAIL_DRAFT` de chuyen tu phong thu bi dong sang thuong luong chu dong.

### Khung tinh ROI gia dinh de tra loi khi bi hoi

- Neu 1 manager tiet kiem `1.5 - 2 gio/ngay`, voi `22 ngay lam viec/thang`, GUARDIAN tiet kiem `33 - 44 gio/thang/nguoi`.
- Neu 1 quyet dinh giam gia sai tren nhom SKU bi ep gia lam mat `2 - 5%` bien loi nhuan, thi viec chan cac case duoi floor margin tao ra gia tri tai chinh lon hon rat nhieu so voi chi phi van hanh MVP.
- Neu he thong giup phat hien som va xu ly dung `10-20` SKU co nguy co cao nhat moi chu ky, day la gia tri tap trung vao nhung diem doanh thu/loi nhuan nhay cam nhat, khong phai cai thien dan trai.

### Cach noi impact gon trong 1 cau

"GUARDIAN bien pricing operations tu mot quy trinh thu cong cham va mui rui ro thanh mot he thong ra quyet dinh co tro ly AI, co kiem soat con nguoi, va co kha nang bao ve bien loi nhuan tren quy mo 200 SKU da kenh."

## 3. Bo cau hoi Q&A Phong thu (Defensive Q&A Bank)

### 1. "Neu scraper fail hoac bi chan IP khi demo thi sao?"

Tra loi:
"Chung toi da thiet ke pipeline theo huong defensive execution. Moi nhanh scrape that bai deu fallback xuong kenh khac, va neu van khong duoc thi he thong dung simulator deterministic de khong lam chet toan bo quy trinh demo. Nghia la demo van tiep tuc, CPI va agent workflow van chay."

### 2. "Day co that su la Agentic AI khong, hay chi la mot rule engine co giao dien dep?"

Tra loi:
"No la mot hybrid agentic workflow. He thong co orchestrator, co state graph cho Margin Guardian, co tool calling, co ranking, co action queue, co verification sau approval. Chung toi cung noi thang rang phan suy luan kinh doanh hien tai la rule-based + tool-based, chua phai free-form LLM autonomy, va chinh dieu do lam no an toan hon cho bai toan pricing."

### 3. "Lam sao dam bao AI khong tu y huy margin?"

Tra loi:
"Co 2 lop chan. Lop 1 la `Margin Guardian` tinh `margin_if_matched_pct` va so voi `min_margin`. Lop 2 la Human-in-the-loop: AI chi tao action `Pending`, va chi khi nguoi dung bam `Approve` thi backend moi ap gia moi va tinh lai CPI."

### 4. "He thong nay co scale duoc vuot qua 200 SKU khong?"

Tra loi:
"Co ve kien truc, co. Hien tai day la MVP hackathon, nen scheduler va runtime dang chay in-process. Nhung schema, API, channel intelligence, action queue va data model da tach ro. Buoc tiep theo de scale la dua scraper va agent runtime sang queue worker/distributed scheduler, thay vi thay doi toan bo logic nghiep vu."

### 5. "Du lieu gia doi thu co chinh xac khong khi marketplace co voucher, combo va noise?"

Tra loi:
"Chung toi khong tin vao gia niem yet thuan. Code da map `net_price`, tru voucher, nhan dien combo/bundle, loai record `OUT_OF_STOCK`, `is_suspicious`, va chi tinh CPI tren latest clean observation. Diem khac biet cua GUARDIAN la khong nhin gia ban be mat, ma nhin gia thuc chien co the hanh dong."

### Cau dong khi muon tra loi rat ngan

"Chung toi uu tien 3 thu: su that thuong mai, kiem soat bien loi nhuan, va quyen phe duyet cua con nguoi. Moi quyet dinh trong demo deu quay quanh 3 nguyen tac do."

## 4. Khai bao Cong cu / Bonus Prize Disclosure

### Danh sach cong cu, framework, database, va platform dang co dau vet thuc te trong codebase

- Backend framework: `FastAPI`
- ASGI server: `Uvicorn`
- ORM / database access: `SQLAlchemy`
- Schema / settings validation: `Pydantic`, `pydantic-settings`
- Database local runtime: `SQLite`
- Database production-compatible: `PostgreSQL`
- Cache / infra config co san trong du an: `Redis`
- Agent orchestration / state graph: `LangGraph`
- Observability / tracing: `Langfuse`
- Marketplace scraping platform: `Apify`
- Anti-bot / web unlocker: `Bright Data Web Unlocker API`
- Web crawling fallback: `Crawl4AI`
- Browser automation fallback: `Playwright`
- HTTP / parsing utilities: `Requests`, `BeautifulSoup`
- Frontend framework: `React`
- Frontend build tool: `Vite`
- API client frontend: `Axios`
- Charting library: `Recharts`
- Icon library: `Lucide React`

### Tuyen bo trung thuc ve model AI

"Trong codebase runtime hien tai, chung toi **chua tich hop model LLM production** nhu GPT hay model hosted khac vao luong ra quyet dinh. Phan agentic dang duoc van hanh theo **rule-based + tool-based orchestration**, co `LangGraph` de dieu phoi state va `Langfuse` de tracing/kiem toan."

### Cach doc to ten doi tac cong nghe khi pitch

"Stack thuc te cua chung toi gom `FastAPI`, `SQLAlchemy`, `SQLite/PostgreSQL`, `LangGraph`, `Langfuse`, `Apify`, `Bright Data Web Unlocker API`, `Crawl4AI`, `Playwright`, `React`, `Vite`, `Axios`, va `Recharts`."
