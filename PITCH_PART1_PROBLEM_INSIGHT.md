# PITCH PART 1 - PROBLEM & INSIGHT

## 1. One-sentence Problem Statement

Commercial Team của Guardian đang thiếu một **single source of truth đa kênh** để nhìn ra **giá thực chiến** của đối thủ theo thời gian thực, vì giá trên marketplace không còn là giá niêm yết đơn thuần mà bị bẻ cong bởi voucher, flash sale, combo, trạng thái hết hàng và cả dữ liệu nhiễu, khiến mọi quyết định pricing thủ công dễ chậm, sai và mất biên lợi nhuận.

## 2. Quantitative Evidence

- Hệ thống demo hiện tại đã seed đúng **200 SKU**, **6 kênh cạnh tranh**, **1.200 competitor links** và **8.400 dòng lịch sử giá**, được khóa bằng test [backend/tests/test_demo_seed.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/tests/test_demo_seed.py:7).
- 6 kênh đang xuất hiện thực tế trong seed/test là: **Shopee, Lazada, TikTok Shop, GrabMart, Pharmacity, Hasaki** theo [backend/tests/test_demo_seed.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/tests/test_demo_seed.py:16) và cũng được importer map sẵn ở [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:21).
- Từ chính `data/competitor_mock.csv`, audit count cho thấy bộ demo đang giữ **7 snapshot thời gian** cho mỗi tổ hợp SKU x kênh. Với 200 SKU x 6 kênh x 7 snapshot = **8.400 price rows**. Nghĩa là chỉ riêng dataset demo, đội commercial đã phải theo dõi thủ công **8.400 biến động giá/promo** nếu không có hệ thống.
- Logic channel intelligence không chỉ nhìn “có giá hay không”, mà còn thống kê riêng `promotion_sku`, `voucher_sku`, `bundle_sku`, `flash_sale_sku`, `price_gap_pct`, `configured_channels`, `channels_with_data` trong [backend/app/services/channel_intelligence.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/channel_intelligence.py:81). Điều này cho thấy bài toán không còn là so sánh bảng giá tĩnh, mà là quản trị một ma trận biến động giá, độ phủ và chất lượng dữ liệu.
- Alert engine bật cảnh báo khi CPI lệch khỏi parity quá **10%** (`underprice_threshold = 0.10`, `overprice_threshold = 0.10`) theo [backend/data/config.json](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/data/config.json) và [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:71).
- Với từng đối thủ, nếu competitor rẻ hơn Guardian quá ngưỡng underprice 10% thì hệ thống tạo alert `Competitor Undercutting`; nếu rẻ hơn **trên 20%** thì severity bị nâng lên **High** tại [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:95).

## 3. The "Aha!" Business Insight

Điểm bẫy lớn nhất của pricing intelligence đa kênh là: **giá niêm yết không phải giá thực chiến**. Backend hiện tại đã code rất rõ điều này.

- Hàm `map_marketplace_result()` ưu tiên `effective_price` hoặc `net_price`; nếu chưa có thì lấy `sale_price`, trừ tiếp **voucher**, và còn xử lý cả **bundle_price / bundle_quantity** để quy đổi về đơn giá thực nhận trong [backend/app/services/platform_mappers.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/platform_mappers.py:5).
- Bộ test xác nhận rất cụ thể case “giá sau voucher”: `price_before_discount = 500.000`, `price = 450.000`, `voucher_info = "Voucher 20k"`, `promotion_name = "Flash Sale"` thì `net_price` cuối cùng phải là **430.000**, không phải 500.000 và cũng không phải 450.000, tại [backend/tests/test_ingestion_and_mapping.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/tests/test_ingestion_and_mapping.py:8).
- CPI đang được tính trên **latest clean observation per channel**, sau khi loại trừ record `OUT_OF_STOCK`, `net_price = None`, và `is_suspicious = True`, rồi lấy `guardian_price / average_competitor_net_price * 100` trong [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:12). Nói cách khác, hệ thống không so Guardian với “giá ảo”, mà so với **giá net sạch và còn mua được**.
- Channel intelligence cũng đang gắn cờ riêng số SKU có voucher, bundle và flash sale, nên đội commercial không chỉ biết “đối thủ rẻ hơn”, mà biết **đối thủ đang rẻ hơn vì cơ chế gì** ở [backend/app/services/channel_intelligence.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/channel_intelligence.py:89).

Khoảnh khắc “Aha!” về business là ở chỗ: nếu Guardian chỉ đi scrape giá tĩnh theo một thời điểm cố định, team sẽ liên tục bị đánh lừa bởi các chiến thuật như **voucher ẩn, flash sale ngắn hạn, combo làm méo đơn giá và các record nhiễu/honeypot**. Codebase hiện tại đã phản ánh đúng thực tế đó bằng việc:

- chuẩn hóa `net_price` thay vì tin vào `raw_price`,
- loại bỏ record nghi ngờ và hết hàng trước khi tính CPI,
- theo dõi latest observation theo từng kênh,
- và đẩy alert ngay khi price gap vượt ngưỡng kinh doanh.

Vì vậy, giá trị cốt lõi của hệ thống Real-time Agentic này không phải là “xem giá đối thủ”, mà là tạo ra **sự thật thương mại có thể hành động được** giữa một thị trường mà giá bán đang bị che giấu sau nhiều lớp khuyến mại động.

## Appendix: Code-based Evidence

### A. Danh sách kênh / đối thủ đang được định nghĩa trong code

- Importer định nghĩa 6 platform: **Shopee, Lazada, TikTok Shop, GrabMart, Pharmacity, Hasaki** tại [backend/app/services/data_ingestion.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/data_ingestion.py:21).
- Seed/test xác nhận đúng 6 kênh đó trong dữ liệu demo tại [backend/tests/test_demo_seed.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/tests/test_demo_seed.py:16).
- Có một nuance vận hành: `MONITORED_CHANNELS` mặc định trong channel intelligence hiện chỉ hard-code 4 kênh nền là **Shopee, Lazada, Pharmacity, Hasaki**, sau đó mới extend thêm các kênh quan sát được từ dữ liệu thực tại [backend/app/services/channel_intelligence.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/channel_intelligence.py:11).

### B. Logic Effective Net Price đang bóc tách gì

- Có xử lý `effective_price`/`net_price` nếu upstream đã trả về sẵn.
- Có xử lý **bundle/combo** thông qua `bundle_price / bundle_quantity`.
- Có xử lý **voucher** bằng cả field số (`voucher_discount`, `voucher_amount`, `voucher_value`) lẫn parse text như `20k`.
- Có xử lý `promo_mechanics` như **Flash Sale** để giữ ngữ cảnh promotion.
- Test chuẩn đang chứng minh giá effective sau voucher tại [backend/tests/test_ingestion_and_mapping.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/tests/test_ingestion_and_mapping.py:8).

### C. Logic CPI, Price Gap và ngưỡng báo động

- CPI product-level: `guardian_price / avg(latest clean competitor net_price) * 100` tại [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:24).
- `price_gap_pct` ở channel summary đang được biểu diễn là `cpi - 100` tại [backend/app/services/channel_intelligence.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/channel_intelligence.py:107).
- CPI vượt parity quá **+10%** thì `Overpriced`; thấp hơn parity quá **-10%** thì `Underpriced` tại [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:77).
- Alert đỏ mạnh nhất là `Competitor Undercutting` khi đối thủ rẻ hơn Guardian quá ngưỡng `underprice_threshold`; severity lên **High** nếu đối thủ rẻ hơn **trên 20%** tại [backend/app/services/cpi_calculator.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/app/services/cpi_calculator.py:104).

### D. Quy mô dữ liệu demo

- `200` SKU, `8.400` competitor price rows, `1.200` competitor links, `6` kênh: [backend/tests/test_demo_seed.py](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/backend/tests/test_demo_seed.py:7).
- Từ file dữ liệu, cấu trúc thực tế là **200 SKU x 6 kênh x 7 ngày snapshot = 8.400 dòng lịch sử giá** trên [data/sku_master.csv](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/data/sku_master.csv) và [data/competitor_mock.csv](/F:/JOB/GenAI%20Fund%20-%20HACKATHON/P3_TRACK-DETAIL-AND-HOSPILALITY/data/competitor_mock.csv).
