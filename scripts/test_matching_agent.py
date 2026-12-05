import os
import sys

# Set standard output to handle UTF-8 printing safely on Windows
if sys.platform.startswith("win"):
    import io

    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

# Add backend directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.scraper.scraper_engine import _match_score


def run_matching_test():
    print("======================================================================")
    print("HE THONG KIEM THU KHU NHIEU DU LIEU & SO KHOP CHUOI (_match_score)")
    print("======================================================================")

    target_barcode = "7612345678901"
    target_product_name = "Sữa Rửa Mặt Cetaphil Dịu Lành Cho Da Nhạy Cảm 500ml"
    target_price = 385000.0
    similarity_cutoff = 0.50

    print("Target Product:")
    print(f"   - Barcode: {target_barcode}")
    print(f"   - Standard Name: '{target_product_name}'")
    print(f"   - Guardian Price: {target_price:,.0f} VND")
    print(f"   - Similarity Cutoff: {similarity_cutoff}")
    print("----------------------------------------------------------------------")

    test_cases = [
        {
            "id": 1,
            "description": "Test nhiễu dung tích & sai lệch sản phẩm (Kiểm tra từ chối)",
            "competitor_input": "Nước tẩy trang Bioderma Sensibio H2O 100ml",
            "candidate_price": 145000.0,
        },
        {
            "id": 2,
            "description": "Test trùng thương hiệu & dung tích 500ml (Kiểm tra khớp chuẩn)",
            "competitor_input": "Sữa rửa mặt Cetaphil dịu lành cho da nhạy cảm 500ml chính hãng",
            "candidate_price": 349000.0,
        },
    ]

    for case in test_cases:
        score = _match_score(
            target_product_name,
            target_price,
            case["competitor_input"],
            case["candidate_price"],
        )
        is_matched = score >= similarity_cutoff
        decision = "APPROVED & MATCHED" if is_matched else "REJECTED (Mismatched product/volume)"

        print(f"[Case {case['id']}] {case['description']}:")
        print(f"   - Đầu vào đối thủ: '{case['competitor_input']}' ({case['candidate_price']:,.0f} VND)")
        print(f"   - Điểm so khớp (_match_score): {score:.2f}")
        print(f"   - Trạng thái xử lý: {decision}")
        print("----------------------------------------------------------------------")

    print("Thử nghiệm hoàn tất.")
    print("======================================================================")


if __name__ == "__main__":
    run_matching_test()
