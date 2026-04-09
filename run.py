#!/usr/bin/env python3
"""
Phân tích dữ liệu Hotel Review (Python version) cho Lab 02.
File này dùng để chạy nhanh kết quả mà không cần cài đặt Apache Pig.
Logic xử lý tương đương hoàn toàn với các script trong apache_pig/.
"""

import csv
from collections import Counter, defaultdict
from pathlib import Path

def get_root() -> Path:
    return Path(__file__).resolve().parent

def load_stopwords(path: Path) -> set:
    stops = set()
    if not path.exists():
        print(f"Lỗi: Không tìm thấy file stopword tại {path}")
        return stops
    with path.open(encoding="utf-8") as f:
        for line in f:
            w = line.strip().lower()
            if w:
                stops.add(w)
    return stops

def normalize_text(text: str) -> str:
    """Chuyển chữ thường và thay thế dấu câu bằng khoảng trắng (giống Pig REPLACE)."""
    t = text.strip().lower()
    for ch in ",.!?;":
        t = t.replace(ch, " ")
    return t

def tokenize(text: str) -> list:
    return [w for w in normalize_text(text).split() if w]

def load_data(review_path: Path, stops: set):
    """
    Load dữ liệu từ CSV và tiền xử lý.
    Trả về:
      raw_segments: danh sách các dòng gốc (dict)
      token_rows: danh sách từng từ ứng với dòng gốc (sau khi lọc stopword)
    """
    raw_segments = []
    token_rows = []
    if not review_path.exists():
        print(f"Lỗi: Không tìm thấy file dữ liệu tại {review_path}")
        return raw_segments, token_rows

    with review_path.open(encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            parts = line.split(";")
            if len(parts) < 5:
                continue
            
            row = {
                "review_id": parts[0],
                "comment": parts[1],
                "category": parts[2],
                "aspect": parts[3],
                "sentiment": parts[4].strip(),
            }
            raw_segments.append(row)
            
            # Tiền xử lý từ (Task 1)
            for w in tokenize(row["comment"]):
                if w not in stops:
                    token_rows.append({**row, "word": w})
                    
    return raw_segments, token_rows

def save_tsv(path: Path, rows: list):
    """Lưu kết quả ra file theo định dạng Pig (tab-separated, không header)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        # Pig mặc định không viết header, chỉ viết dữ liệu cách nhau bằng tab
        writer = csv.writer(f, delimiter="\t")
        writer.writerows(rows)

def main():
    root = get_root()
    data_dir = root / "data"
    output_dir = root / "output"
    
    review_file = data_dir / "hotel-review.csv"
    stop_file = data_dir / "stopwords.txt"
    
    print("--- Đang bắt đầu xử lý dữ liệu ---")
    stops = load_stopwords(stop_file)
    raw_segments, token_rows = load_data(review_file, stops)
    
    if not raw_segments:
        return

    # Task 1: Toàn bộ tokens đã làm sạch
    print("Đang xử lý Task 1...")
    t1_rows = [[r["review_id"], r["category"], r["aspect"], r["sentiment"], r["word"]] for r in token_rows]
    save_tsv(output_dir / "output1" / "part-r-00000", t1_rows)

    # Task 2a: Tần suất từ > 500
    print("Đang xử lý Task 2a...")
    wc = Counter(r["word"] for r in token_rows)
    t2a_rows = sorted([[w, c] for w, c in wc.items() if c > 500], key=lambda x: -x[1])
    save_tsv(output_dir / "output2a" / "part-r-00000", t2a_rows)

    # Task 2b: Số bình luận theo Category
    print("Đang xử lý Task 2b...")
    cat_counts = Counter(r["category"] for r in raw_segments)
    save_tsv(output_dir / "output2b" / "part-r-00000", sorted(cat_counts.items(), key=lambda x: -x[1]))

    # Task 2c: Số bình luận theo Aspect
    print("Đang xử lý Task 2c...")
    asp_counts = Counter(r["aspect"] for r in raw_segments)
    save_tsv(output_dir / "output2c" / "part-r-00000", sorted(asp_counts.items(), key=lambda x: -x[1]))

    # Task 3a & 3b: Phân tích cảm xúc theo Aspect
    print("Đang xử lý Task 3...")
    neg_asp = Counter(r["aspect"] for r in raw_segments if r["sentiment"] == "negative")
    pos_asp = Counter(r["aspect"] for r in raw_segments if r["sentiment"] == "positive")
    save_tsv(output_dir / "output3a" / "part-r-00000", sorted(neg_asp.items(), key=lambda x: -x[1]))
    save_tsv(output_dir / "output3b" / "part-r-00000", sorted(pos_asp.items(), key=lambda x: -x[1]))

    # Helper cho Task 4 & 5
    def get_top5(words_list, filter_fn=None):
        filtered = words_list if not filter_fn else [r for r in words_list if filter_fn(r)]
        stats = defaultdict(Counter)
        for r in filtered:
            stats[r["category"]][r["word"]] += 1
        
        final_rows = []
        for cat in sorted(stats.keys()):
            top5 = stats[cat].most_common(5)
            for word, count in top5:
                final_rows.append([cat, word, count])
        return final_rows

    # Task 4a & 4b: Top 5 từ tích cực/tiêu cực theo Category
    print("Đang xử lý Task 4...")
    save_tsv(output_dir / "output4a" / "part-r-00000", get_top5(token_rows, lambda r: r["sentiment"] == "positive"))
    save_tsv(output_dir / "output4b" / "part-r-00000", get_top5(token_rows, lambda r: r["sentiment"] == "negative"))

    # Task 5: Top 5 từ liên quan nhất theo Category
    print("Đang xử lý Task 5...")
    save_tsv(output_dir / "output5" / "part-r-00000", get_top5(token_rows))

    print(f"\n--- Xong! Kết quả đã được lưu vào thư mục: {output_dir} ---")
    print("Bạn có thể mở từng thư mục con để xem file part-r-00000.")

if __name__ == "__main__":
    main()
