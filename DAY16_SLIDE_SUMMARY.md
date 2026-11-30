# BÁO CÁO TỔNG HỢP NỘI DUNG SLIDE BÀI GIẢNG DAY 16

**Khóa học:** AI.20K - Cohort 5 (L2-3)  
**Bài học:** Day 16: Thu thập dữ liệu nâng cao (*Advanced Data Collection*)  
**Đơn vị:** VinUniversity · 2026 · Bản V3  
**Thời lượng:** 240 phút (120 phút lý thuyết + 120 phút thực hành)  
**Tài liệu gốc:** File PDF 63 trang (`day16-thu-thap-nang-cao-v3.pdf`)

---

## I. TỔNG QUAN VÀ MỤC TIÊU BÀI HỌC (Slides 1–3)

### 1. Mục tiêu đào tạo
Sau buổi học, học viên có khả năng:
1. **Hiểu yêu cầu:** Chuyển yêu cầu từ nhóm phát triển mô hình thành tiêu chí thu thập và nghiệm thu có thể đo lường được (*Data Contract*).
2. **Tìm đúng dữ liệu:** Phát hiện nhóm lỗi (error slices), tìm ảnh/video phù hợp, kể cả các tình huống hiếm (*corner cases/edge cases*).
3. **Kiểm tra dữ liệu:** Đánh giá ma trận độ phủ (*coverage matrix*), quyền sử dụng (licensing/legal), trùng lặp (*deduplication*) và sự khác biệt với thực tế (*domain gap*).
4. **Thực hiện PoC:** Tự nghiên cứu một bài toán dữ liệu và triển khai một thử nghiệm nhỏ (*Proof of Concept*) có đối chứng và đo lường được.

### 2. Khung thời gian (4 giờ / 240 phút)
* **00–25 phút:** Đọc yêu cầu và phân tích lỗi mô hình; viết yêu cầu bổ sung dữ liệu.
* **25–55 phút:** Tìm dữ liệu có chủ đích và kỹ thuật mới; thảo luận lựa chọn phương pháp.
* **55–75 phút:** Kiểm tra độ phủ và rò rỉ dữ liệu; đọc ma trận độ phủ.
* **75–95 phút:** Bộ dữ liệu công khai và giấy phép; chọn nguồn có thể sử dụng hợp pháp.
* **95–120 phút:** Chuyển nhãn, tự thu có đồng ý (*consent*) và tổng kết.
* **120–240 phút:** Thực hành nghiên cứu và xây dựng PoC theo 5 đề tài lab; trình bày kết quả.

---

## II. PHẦN 1: ĐỌC YÊU CẦU VÀ PHÂN TÍCH LỖI (Slides 4–11)

### 1. Tư duy Data-Centric AI
* Lỗi của mô hình là đầu vào cho vòng lặp thu thập tiếp theo:  
  $$\text{Yêu cầu} \rightarrow \text{Đánh giá} \rightarrow \text{Thu thập} \rightarrow \text{Gán nhãn} \rightarrow \text{Đo lại}$$
* Nếu hiệu năng không tăng sau khi nạp thêm dữ liệu, cần xem lại giả thuyết về nguyên nhân lỗi thay vì tiếp tục thu gom vô tội vạ.

### 2. Phạm vi vận hành (ODD - Operational Design Domain)
* **Ngoài xe:** Loại đường, thời điểm (ngày/đêm), thời tiết (khô/mưa/sương), khu vực địa lý, dải tốc độ, thông số cảm biến (chuẩn ASAM OpenODD).
* **Trong cabin (DMS/OMS):** Vị trí ghế, góc đặt camera, dải sóng (RGB vs hồng ngoại IR), điều kiện chiếu sáng, tư thế người, mức độ che khuất (*occlusion*).
* **Ngoài phạm vi:** Xác định rõ các điều kiện hệ thống chưa hỗ trợ và cơ chế xử lý dự phòng an toàn.

### 3. Hợp đồng dữ liệu (Data Contract)
Mỗi yêu cầu thu thập phải có tiêu chí nghiệm thu rõ ràng:
* **Mục tiêu:** Ví dụ Recall người đi bộ trong cảnh đêm mưa đạt $\ge 75\%$ ở ngưỡng $\text{IoU} \ge 0.5$.
* **Cảm biến & cảnh:** Camera trước $1920 \times 1080$, đô thị, có mưa và không mưa.
* **Quy chuẩn nhãn:** Lớp `person`, `cyclist`; thống nhất guideline vẽ bounding box.
* **Số lượng:** 200 cảnh đêm mưa độc lập; ít nhất 30% có người kích thước nhỏ; có cảnh âm tính (không có người).
* **Chất lượng & Pháp lý:** Tách theo chuyến xe (drive), kiểm định chất lượng nhãn, quyền sử dụng hợp lệ, có sổ nguồn (*data manifest*).
* **Bàn giao:** Định dạng COCO JSON, người phụ trách, deadline, tiêu chí nghiệm thu.

### 4. Bẫy chỉ số trung bình & Phân tích lát cắt (Slice Metrics)
* Chỉ số trung bình che khuất các cụm lỗi nghiêm trọng.
* *Ví dụ minh họa thực tế:*
  * Ngày khô: Recall **94%**
  * Ngày mưa: Recall **88%**
  * Đêm khô: Recall **71%**
  * Đêm mưa: Recall chỉ còn **38%**
* Báo cáo phải kèm số lượng đối tượng thực tế và điều kiện kiểm thử chi tiết.

### 5. Phân loại nguyên nhân lỗi trước khi quyết định thu thêm
* **Bỏ sót (False Negative - FN):** Do đối tượng quá nhỏ, bị che khuất, mờ nhòe, hoặc ngưỡng tin cậy đặt quá cao. $\rightarrow$ Tìm ảnh tương tự, tinh chỉnh độ phân giải hoặc hạ ngưỡng.
* **Nhận nhầm (False Positive - FP):** Hình in trên áo/xe hoặc phản chiếu gương giống người. $\rightarrow$ Tìm mẫu dễ nhầm (hard negatives), rà soát lại nhãn.
* **Sai lớp / Sai khung:** Nhãn không đồng nhất, tên lớp lệch, guideline vẽ box không khớp. $\rightarrow$ Sửa guideline gán nhãn, ánh xạ lại lớp.
* **Lỗi phần cứng / Cảm biến:** Vùng mù camera, resize sai tỷ lệ aspect ratio. $\rightarrow$ Không thể bù bằng việc thu thêm ảnh; phải đổi vị trí đặt camera hoặc sửa pipeline tiền xử lý.

### 6. Cách xếp thứ tự ưu tiên (Priority Scoring)
* **Quy tắc tính điểm ưu tiên minh họa:**
  $$\text{Điểm ưu tiên} = \frac{\text{Mức nghiêm trọng} \times \text{Tần suất} \times \text{Tỷ lệ lỗi}}{\text{Chi phí thu}}$$

---

## III. PHẦN 2: TÌM DỮ LIỆU CÓ CHỦ ĐÍCH (Slides 12–21)

### 1. Khai thác dữ liệu sẵn có (Data Mining)
Quy trình 5 bước:  
$$\text{Lọc (Filter)} \rightarrow \text{Tìm kiếm (Search)} \rightarrow \text{Xếp hạng (Rank)} \rightarrow \text{Chọn lọc (Select)} \rightarrow \text{Xác minh (Verify)}$$

### 2. Bài toán chi phí cho tình huống hiếm (Rare Events)
* Nếu một sự kiện hiếm có xác suất $1/10.000$, để thu thập được **200 sự kiện**, số lần quan sát ngẫu nhiên kỳ vọng lên tới:
  $$\frac{200}{1/10.000} = 2.000.000 \text{ quan sát}$$
* $\rightarrow$ Thu thập ngẫu nhiên là bất khả thi về mặt kinh tế; bắt buộc phải tìm có chủ đích dựa trên tín hiệu đặc trưng.

### 3. Phương pháp tìm kiếm & Mẫu dữ liệu
* **Phương pháp tìm kiếm:**
  1. *Lọc Metadata:* Nhanh nhưng phụ thuộc độ chính xác của metadata.
  2. *Kích hoạt theo sự kiện (Event-triggered):* Lưu lại đoạn log khi có tín hiệu cảm biến hoặc khi 2 phiên bản model bất đồng dự đoán.
  3. *Tìm ảnh tương tự (Similarity search):* Dùng vector embedding từ ảnh mẫu lỗi.
  4. *Diễn cảnh (Staged/Actor) hoặc Mô phỏng (Simulation):* Dành cho ca cực hiếm nhưng phải chấp nhận rủi ro domain gap.
* **Phân loại mẫu:**
  * **Hard Positive:** Có đối tượng thật nhưng khó phát hiện (người nhỏ, che khuất) $\rightarrow$ Giúp giảm FN (tăng Recall).
  * **Hard Negative:** Không có đối tượng nhưng mô hình dễ nhận nhầm $\rightarrow$ Giúp giảm FP (tăng Precision).
  * **Mẫu thông thường:** Giữ lại để tránh trôi phân phối (*distribution shift*).

### 4. Kỹ thuật Embedding & So sánh công nghệ
* **Quy trình:** Trích xuất vector đặc trưng $\rightarrow$ Tính Cosine Similarity $\rightarrow$ Lấy Top-K $\rightarrow$ Deduplicate $\rightarrow$ Human verify.
* **So sánh công cụ:**
  * **CLIP:** Tìm kiếm text-to-image hoặc image-to-image linh hoạt; điểm yếu là dễ bỏ sót đối tượng nhỏ/chi tiết cục bộ.
  * **DINOv3 (2025):** Học tự giám sát thị giác vượt trội; xuất sắc trong phân cụm, tìm ảnh tương đồng và phát hiện gần trùng; không mặc định hỗ trợ text query.
  * **VLM (Vision-Language Models):** Diễn giải ngữ cảnh phức tạp nhưng chi phí cao, cần kiểm soát quyền riêng tư khi dùng API ngoài.
* **Active Learning:** Kết hợp giữa *Độ không chắc chắn (Uncertainty)*, *Độ đa dạng (Diversity)* và *Mẫu lỗi đã biết (Known errors)*. Nghiên cứu CVPR 2025 ("Uncertainty Meets Diversity") chứng minh đạt >85% hiệu năng với chỉ 10% ngân sách gán nhãn.
* **FiftyOne:** Công cụ trực quan hóa, tích hợp Dataset Zoo, FiftyOne Brain (similarity, uniqueness), lọc Views và export dataset.

---

## IV. PHẦN 3: KIỂM TRA ĐỘ PHỦ VÀ CHỐNG RÒ RỈ (Slides 22–26)

### 1. Ma trận độ phủ (Coverage Matrix)
* Phải xây dựng dựa trên ODD, tính theo **cảnh độc lập (independent scenes)** thay vì số khung hình (frames).
* Ví dụ: Ma trận Thời điểm (Ngày/Đêm) $\times$ Thời tiết (Khô/Mưa/Sương) với chỉ tiêu 200 cảnh/ô.

### 2. Xử lý ảnh trùng lặp (Deduplication)
* **Trùng tuyệt đối:** Băm SHA-256.
* **Gần trùng (Near-duplicate):** Dùng Perceptual Hash (pHash) hoặc cosine similarity embedding.
* **Cùng nhóm (Group/Trip):** Gộp theo `scene_id`, `drive_id`, `subject_id`.

### 3. Phân chia tập dữ liệu chống rò rỉ (Data Leakage)
* **Tách biệt nghiêm ngặt:** Phải chia split theo *chuyến xe (drive), cảnh (scene), người tham gia (subject)*.
* **Tập đại diện (Representative test set)** và **Tập thử thách (Challenge test set)** tách riêng để đo đạc khách quan.

---

## V. PHẦN 4: DỮ LIỆU CÔNG KHAI VÀ PHÁP LÝ (Slides 27–31)

### 1. Cẩn trọng với các bộ dữ liệu công khai
* **DMD:** Bản sửa đổi 2026 chỉ còn RGB của một phần tài xế; toàn bộ dữ liệu IR, Depth, Simulator đã bị gỡ. Không tự ý đổi ảnh xám thành ảnh IR.
* **Drive&Act:** Dữ liệu tài xế đa góc nhìn, lưu ý điều khoản phi thương mại.

### 2. Giấy phép Creative Commons (CC)
* **BY:** Bắt buộc ghi công.
* **NC:** Chỉ dùng phi thương mại.
* **SA:** Chia sẻ tương tự.
* **ND:** Cấm sản phẩm phái sinh.
* **Bản quyền tập dữ liệu:** KITTI (CC BY-NC-SA 3.0), Cityscapes/BDD100K/Waymo/nuScenes có điều khoản nghiêm ngặt riêng.
* **Sổ nguồn (Data Manifest):** Ghi rõ `source_name`, `license`, `url`, `approved_use`, `checksum`.

---

## VI. PHẦN 5: CHUẨN BỊ DỮ LIỆU BÀN GIAO (Slides 32–38)

### 1. Các định dạng Bounding Box
* **KITTI (xyxy):** $[x_{\min}, y_{\min}, x_{\max}, y_{\max}]$
* **COCO (xywh):** $[x_{\min}, y_{\min}, w, h]$
* **YOLO (normalized cx cy w h):** $[\frac{x_{\text{center}}}{W}, \frac{y_{\text{center}}}{H}, \frac{w}{W}, \frac{h}{H}]$

### 2. Ánh xạ nhãn (Label Mapping)
* `Person_sitting` $\neq$ `Pedestrian`.
* `DontCare` / `iscrowd` phải giữ là ignore, **không được coi là background**.
* Kiểm tra 2 chiều ($A \rightarrow B \rightarrow A$) để đảm bảo sai số $\approx 0$.

### 3. Tự thu thập & Pháp lý Việt Nam
* Thu diễn cảnh trong cabin xe: chỉ thực hiện khi **xe đỗ an toàn**.
* Tuân thủ Luật Bảo vệ dữ liệu cá nhân **91/2025/QH15** và Nghị định **356/2025/NĐ-CP**.
* Ẩn danh hóa mã người `P0xx`, che mặt / biển số xe.

---

## VII. PHẦN 6: NĂM ĐỀ BÀI THỰC HÀNH LAB (Slides 39–55)
1. **Đề A (Mining Failures):** Tìm ảnh chứa người nhỏ/ở xa mà mô hình bỏ sót.
2. **Đề B (Natural Language Search):** Dùng CLIP/VLM tìm kiếm ảnh theo mô tả tình huống hiếm.
3. **Đề C (Active Learning & Diversity):** Chọn 15–25 ảnh khó & đa dạng nhất qua clustering.
4. **Đề D (Coverage & Deduplication):** Lọc gần trùng (pHash), lập ma trận độ phủ.
5. **Đề E (Data Conversion Pipeline):** Xây dựng pipeline chuyển đổi định dạng và nhãn.

---

## VIII. TÀI LIỆU THAM KHẢO CHÍNH (Slides 61–63)
Gồm 28 tài liệu: ASAM OpenODD [R01], ASAM OpenLABEL [R02], CVPR 2025 Active Learning [R03], Meta DINOv3 2025 [R04, R05], OpenAI CLIP [R06], FiftyOne [R10, R11, R24], BDD100K [R12], KITTI [R13], Cityscapes [R14], COCO [R19, R25], Luật 91/2025/QH15 [R21], Nghị định 356/2025/NĐ-CP [R22].
