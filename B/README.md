# Day 16 · Đề B · Tìm tình huống hiếm từ mô tả

Biến mô tả tình huống thành tiêu chí để kiểm từng kết quả tìm kiếm. So sánh hai cách tìm trên cùng kho. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề B. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Viết tình huống trong `protocol.scenario` và cách xác nhận một kết quả đúng trong `protocol.verification_rule`. Chọn `image` hoặc `clip` cho `evaluation_unit`. Dùng clip nếu tiêu chí đòi bằng chứng theo thời gian.
- Điền `evidence/selected.csv` với `method=baseline` cho cách tìm đơn giản và `method=proposed` cho cách của nhóm. Dùng cùng kho và cùng `K` (số kết quả cần kiểm mỗi cách). Đánh `rank` từ 1 đến `K` cho mỗi cách.
- Kiểm thủ công từng kết quả. Điền `verified=true` nếu đúng tình huống và `false` nếu đã kiểm và kết quả sai. Một mẫu xuất hiện ở cả hai danh sách dùng cùng kết quả xác minh.
- Tính **precision@K = số kết quả đúng trong K kết quả đầu ÷ K**. Ghi tử số, mẫu số, số nhóm cảnh và một ví dụ sai. Nếu chưa xác minh đủ K, nộp các dòng đã kiểm và ghi rõ phần còn thiếu.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "B",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "clip",
    "baseline": {
      "name": "Lọc theo metadata",
      "seed": null
    },
    "proposed": {
      "name": "Tìm theo mô tả",
      "seed": null
    },
    "split_rule": "Chốt kho clip trước khi tìm.",
    "verification_rule": "Xem từng clip và xác minh người đi bộ di chuyển từ bên này sang bên kia đường.",
    "k": 2,
    "scenario": "Một người đi bộ băng qua đường."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
clip-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,clip-02,false,README.md
baseline,2,clip-03,true,README.md
proposed,1,clip-01,true,README.md
proposed,2,clip-03,true,README.md
```

Kết quả ví dụ: precision@2 của đối chứng là **1/2 (50%)** và của cách nhóm đề xuất là **2/2 (100%)**.

## Khung báo cáo nộp bài

### Vấn đề và nghiên cứu

* **Phạm vi bài toán & Tình huống (Scenario):** Tìm kiếm các ảnh thuộc tình huống góc/hiếm (*edge case*) trong bài toán nhận diện người đi bộ cho xe tự hành/hệ thống ADAS: **"Một người đi bộ đang đi hoặc đứng ngoài đường phố/vỉa hè và tay cầm/che một chiếc ô đang mở"** (`A pedestrian walking on the street holding an open umbrella`). Khi người đi bộ che ô, phần đầu và thân trên bị che khuất (*occlusion*), dễ gây lỗi bỏ sót (False Negative) cho các mô hình detector thông thường.
* **Giả thuyết:** Phương pháp lọc metadata truyền thống (chỉ kiểm tra sự xuất hiện đồng thời của nhãn `person` và `umbrella` trong annotation) sẽ trả về rất nhiều mẫu nhiễu (False Positive) như: người ngồi trên khán đài, xe bán hàng gắn ô, ô đặt trên thuyền, hoặc ô che nắng cố định. Ngược lại, sử dụng mô hình đa phương thức **CLIP (Contrastive Language-Image Pre-training)** với kỹ thuật **Prompt Ensembling** mô tả ngữ cảnh đường phố và quan hệ hành động ("walking", "holding an open umbrella") sẽ hiểu được ngữ nghĩa không gian và nâng cao đáng kể độ chính xác **Precision@10**.
* **Tài liệu kỹ thuật tham khảo:**
  * Radford et al. (2021), *Learning Transferable Visual Models From Natural Language Supervision (CLIP)*, ICML 2021 [R06].
  * Tài liệu bài giảng Day 16 — *Thu thập dữ liệu nâng cao* (Slides 12–21: Tìm dữ liệu có chủ đích & Vector Embedding Search).
  * Lin et al. (2014), *Microsoft COCO: Common Objects in Context* [R19].

### Dữ liệu và quyền sử dụng

* **Nguồn dữ liệu:** Tập con gồm **200 ảnh** từ bộ dữ liệu **COCO 2017 Validation** (`val2017`), được trích chọn cố định trước khi thử nghiệm (`POOL_SEED = 16`):
  * 60 ảnh có nhãn `umbrella` (bao gồm cả ảnh đường phố, bãi biển, trong nhà, quầy hàng để mô phỏng kho dữ liệu thực tế có nhiều nhiễu).
  * 60 ảnh đường phố có `person` và phương tiện (`car`/`bus`/`bicycle`) nhưng không có `umbrella` (nhiễu đường phố).
  * 80 ảnh ngẫu nhiên còn lại từ `val2017`.
* **Quyền sử dụng & Pháp lý (Dữ liệu & Mô hình):**
  * *Dữ liệu:* Toàn bộ ảnh gốc thuộc tập COCO 2017 (thu thập từ Flickr theo điều khoản sử dụng của Flickr và COCO Terms of Use). Trong `data_manifest.csv`, toàn bộ 18 mẫu xuất hiện trong Top-10 của 2 phương pháp đều được ghi nhận đầy đủ `source_url`, `source_item_id`, `checksum` (SHA-256 rút gọn), `rights_status=allowed`, `approved_use=lab`, `role=pool`.
  * *Mô hình:* Sử dụng trọng số pre-trained **OpenAI CLIP (`ViT-B/32`)** phát hành theo giấy phép mã nguồn mở **MIT License**, được phép sử dụng cho mục đích nghiên cứu, học thuật và thử nghiệm PoC.
* **Chống rò rỉ (Split rule):** Kho ứng viên 200 ảnh (`pool`) được chốt cố định tại `B/data_cache/pool_200.json` trước khi chạy bất kỳ truy vấn nào; không sử dụng tập `test` của mô hình.
* **Giới hạn:** Kích thước kho 200 ảnh là quy mô PoC (Proof of Concept); chưa có metadata thời tiết thực tế (mưa/nắng) nên kết quả vẫn phụ thuộc vào kiểm chứng mắt người.

### Cài đặt và chạy lại

* **Môi trường & Thư viện:** Python 3.13.7, `torch==2.14.0`, `torchvision==0.29.0`, `clip==1.0` (`ViT-B/32`), `numpy==2.2.6`, `pillow==11.3.0` (chi tiết trong [requirements.txt](requirements.txt)).
* **Cấu hình thử nghiệm:** Lưu tại [submission.json](submission.json) (`k = 10`, `evaluation_unit = image`).
* **Các bước chạy lại khi demo:**
  1. Cài đặt thư viện: `pip install -r B/requirements.txt`
  2. Tải COCO `annotations_trainval2017.zip` vào `B/data_cache/annotations.zip` (script tự giải nén `instances_val2017.json`).
  3. Chạy pipeline: `python B/run_track_b.py`
  4. Kiểm tra kết quả đầu ra tại `B/evidence/contact_sheet_baseline.png`, `B/evidence/contact_sheet_proposed.png` và `B/evidence/run_results.json`.

### Đối chứng và kết quả

* **Điều kiện so sánh:** Cả hai phương pháp cùng truy vấn trên một kho cố định 200 ảnh (`coco-2017-val-subset-200`), đánh giá cùng `K = 10` kết quả đầu tiên theo cùng quy tắc xác minh tại `submission.json`. Hai mẫu xuất hiện ở cả hai danh sách (`000000230993` và `000000250137`) giữ nguyên kết quả xác minh nhất quán.
* **Đơn vị đếm:** Ảnh (`image`), tổng số 20 lượt kiểm chứng (18 ảnh duy nhất).

| Phương pháp | Mô tả | Đúng / K | Precision@10 | Bằng chứng |
| :--- | :--- | :---: | :---: | :--- |
| **Baseline** | Lọc metadata COCO (`person` & `umbrella`, `seed=42`) | **4 / 10** | **40.0%** | [contact_sheet_baseline.png](evidence/contact_sheet_baseline.png) |
| **Proposed** | CLIP `ViT-B/32` Prompt Ensembling (3 prompt mô tả ngữ cảnh) | **8 / 10** | **80.0%** | [contact_sheet_proposed.png](evidence/contact_sheet_proposed.png) |
| *Ablation (Thử thách)* | CLIP `ViT-B/32` Single Prompt | *7 / 10* | *70.0%* | [contact_sheet_ablation_single.png](evidence/contact_sheet_ablation_single.png) |

* **Kết luận đối chứng:** Phương pháp đề xuất (CLIP Prompt Ensembling) đạt **Precision@10 = 8/10 (80%)**, vượt trội so với Baseline lọc metadata `seed=42` (**4/10 = 40%**). Khi kiểm chứng mở rộng Baseline trên **5 seed ngẫu nhiên** (`42, 16, 100, 2026, 7`), Precision@10 của Baseline đạt trung bình **44.0% ± 11.4%** (lần lượt 40%, 50%, 30%, 40%, 60%) — khẳng định kết quả vượt trội của CLIP không đến từ may mắn chọn seed.

### Phân tích lỗi và bước tiếp theo

* **Phân tích ca sai (Error Analysis):**
  1. **Ca sai của Proposed — Rank #7 (`000000540280`):** CLIP xếp hạng cao (`score = 0.2942`) cho ảnh **ô tản sáng chụp ảnh trong studio (photography softbox umbrella)**. Nguyên nhân: CLIP nhận diện rất mạnh hình dáng tán ô phát sáng màu trắng nhưng không kiểm tra điều kiện tiên quyết là phải có `person` ở ngoài trời, dẫn đến False Positive.
  2. **Ca sai của Proposed — Rank #8 (`000000339823`):** Ảnh chụp chân dung góc thấp một cô gái cầm ô ren đen trên nền trời xanh hoàn toàn, không có bằng chứng về đường phố hay vỉa hè (`score = 0.2863`).
  3. **Các ca sai tiêu biểu của Baseline:** Rank #1 (`000000155145` - ô trên thuyền sông), Rank #2 (`000000267537` - ngồi khán đài), Rank #3 (`000000289938` - ô gắn xe bán xúc xích). Nguyên nhân: lọc metadata không phân biệt được quan hệ hành động (*cầm ô đi bộ* vs *ngồi dưới ô cố định*).
* **Hướng khắc phục & Bước tiếp theo:**
  * Kết hợp **Hybrid Filtering + Negative Prompting:** Lọc điều kiện có `person` (bằng detector/CLIP ở ngưỡng confidence thấp) giúp loại bỏ ngay ca lỗi `#7` (`000000540280`, không có người). Tuy nhiên, khi kiểm chứng thực tế **Rank #11 (`000000161032`)** để thế chỗ vào Top-10, ảnh này là người cầm ô **trong nhà gạch hoang** (`false`), nên Precision@10 vẫn giữ ở mức **80% (8/10)**. Do đó, cần bổ sung **Negative Prompting** (`"indoors"`, `"studio lighting"`, `"inside building"`) để đẩy các ảnh trong nhà ra khỏi Top-10.
  * Mở rộng thử nghiệm với VLM (hoặc GroundingDINO) để kiểm tra quan hệ không gian giữa bounding box người và ô, cũng như bối cảnh ngoài trời.

### Demo và đóng góp

* **Thành viên & Phân công đóng góp:**
  * `2A202603300` — **Nguyễn Hữu Đăng:** Thiết kế kịch bản & tiêu chí kiểm chứng (`submission.json`), xây dựng pipeline `B/run_track_b.py` (tạo kho 200 ảnh, Baseline & CLIP ViT-B/32).
  * `2A202603314` — **Bạch Đăng Ngọc Tuấn:** Kiểm tra quyền sử dụng dữ liệu, hoàn thiện `data_manifest.csv` và kiểm chứng chất lượng ảnh đối chứng.
  * `2A202603306` — **Vũ Hữu Hưng:** Chạy thực nghiệm mở rộng Ablation Study (Single Prompt vs Prompt Ensembling) và phân tích ca lỗi (`000000540280`, `000000339823`).
  * `2A202603252` — **Phan Đình Giáp:** Tổng hợp báo cáo kỹ thuật (`README.md`), thiết kế bộ 5 slide thuyết minh (`slides.md` / `slides.pdf`) và chuẩn bị demo.
* **Phần thử thách bổ sung (+15đ):** Thực hiện Ablation Study so sánh **Single Prompt** vs **Prompt Ensembling (3 prompts)** tại `B/evidence/contact_sheet_ablation_single.png` và `B/evidence/run_results.json`. Prompt Ensembling giúp tăng điểm tương đồng trung bình (Rank #1 tăng từ `0.3157` lên `0.3337`) và phát hiện được cả trường hợp người đi bộ cầm ô ở khoảng cách xa góc chụp từ trên cao (`000000045596`, Rank #9) mà Single Prompt bỏ lỡ (Single Prompt lấy nhầm `000000577932` không rõ ô).
