---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section {
    font-family: 'Segoe UI', Inter, Arial, sans-serif;
    background: #ffffff;
    color: #1e293b;
    padding: 36px 48px;
    font-size: 22px;
  }
  section.lead {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    color: #f8fafc;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  section.lead h1 {
    color: #ffffff;
    font-size: 46px;
    margin-bottom: 12px;
    line-height: 1.2;
  }
  section.lead h3 {
    color: #93c5fd;
    font-weight: 500;
    margin-top: 0;
  }
  h2 {
    color: #0f172a;
    border-bottom: 3px solid #2563eb;
    padding-bottom: 8px;
    margin-top: 0;
    margin-bottom: 20px;
    font-size: 32px;
  }
  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 24px;
    align-items: start;
  }
  .card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 5px solid #2563eb;
    border-radius: 8px;
    padding: 16px 20px;
  }
  .card-green {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-left: 5px solid #16a34a;
    border-radius: 8px;
    padding: 16px 20px;
  }
  .card-red {
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-left: 5px solid #dc2626;
    border-radius: 8px;
    padding: 16px 20px;
  }
  .kpi-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    margin-bottom: 20px;
  }
  .kpi {
    text-align: center;
    padding: 18px;
    border-radius: 10px;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
  }
  .kpi.win {
    background: #eff6ff;
    border: 2px solid #2563eb;
  }
  .kpi .num {
    font-size: 42px;
    font-weight: 800;
    color: #1e40af;
  }
  .kpi .label {
    font-size: 16px;
    color: #475569;
    margin-top: 4px;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 19px;
  }
  th {
    background: #1e293b;
    color: #ffffff;
    padding: 10px 14px;
    text-align: left;
  }
  td {
    padding: 10px 14px;
    border-bottom: 1px solid #e2e8f0;
  }
  .img-box {
    text-align: center;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px;
  }
  .img-box img {
    width: 100%;
    border-radius: 4px;
  }
  .caption {
    font-size: 15px;
    font-weight: 600;
    margin-top: 6px;
    color: #334155;
  }
---

<!-- _class: lead -->
<!-- _paginate: false -->

# Tìm tình huống hiếm từ mô tả ngôn ngữ
### Day 16 · Đề B · Natural Language Search for Rare Events

<br>

**Tình huống:** *"A pedestrian walking on the street holding an open umbrella."*  
**Công cụ:** OpenAI CLIP (`ViT-B/32`) · COCO 2017 Validation Subset (200 ảnh)

**Thành viên nhóm (VinUni AI20K K5 · L2-3):**
* `2A202603300` — Nguyễn Hữu Đăng
* `2A202603314` — Bạch Đăng Ngọc Tuấn
* `2A202603306` — Vũ Hữu Hưng
* `2A202603252` — Phan Đình Giáp

---

## 1. Bài toán & Thiết kế Đối chứng

<div class="grid-2">
<div class="card">

### Kho dữ liệu & Quy tắc
* **Pool cố định (`seed=16`):** 200 ảnh COCO 2017 val — gồm **18 ảnh `True` (9.0%)** và **182 ảnh `False` (91.0%)** *(61 umbrella, 65 street, 74 random)*.
* **Quyền sử dụng:** `COCO-Terms-Flickr` (`allowed`, đầy đủ SHA-256 trong `data_manifest.csv`).
* **Verification Rule (`K=10`):** Có ít nhất 1 người đi bộ/đứng **ngoài đường phố/vỉa hè** đang cầm hoặc che **ô đang mở** *(loại trừ ô bãi biển, ô studio, trong nhà)*.

</div>
<div class="card">

### Hai phương pháp so sánh
1. **Baseline (Metadata Filtering):**  
   Lọc ảnh có đồng thời nhãn COCO `person` & `umbrella`, lấy ngẫu nhiên $K=10$ (`seed=42`).  
   *Hạn chế:* Không hiểu quan hệ hành động & ngữ cảnh đường phố.
2. **Proposed (CLIP `ViT-B/32` Ensemble):**  
   Trung bình embedding của **3 prompt** mô tả ngữ cảnh đường phố + hành động cầm ô, xếp hạng Cosine Similarity Top-10.

</div>
</div>

---

## 2. Kết quả Đối chứng & Ablation Study

<div class="kpi-row">
  <div class="kpi">
    <div class="num" style="color:#64748b">40% <span style="font-size:20px">/ 22.2%</span></div>
    <div class="label"><b>Baseline (4/10 | 4/18)</b><br>Precision@10 / Recall@10</div>
  </div>
  <div class="kpi win">
    <div class="num">80% <span style="font-size:20px">/ 44.4%</span></div>
    <div class="label"><b>Proposed (8/10 | 8/18)</b><br>Precision@10 / Recall@10</div>
  </div>
  <div class="kpi">
    <div class="num" style="color:#0f766e">70% <span style="font-size:20px">/ 38.9%</span></div>
    <div class="label"><b>Ablation (7/10 | 7/18)</b><br>Precision@10 / Recall@10</div>
  </div>
</div>

| Phương pháp | Precision@10 | Recall@10 *(trên 18 True)* | Nhận xét chính |
| :--- | :---: | :---: | :--- |
| **Baseline** (`person` & `umbrella`, `seed=42`) | **40.0%** *(4/10)* | **22.2%** *(4/18)* | TB 5-seed: 44.0% / Recall 24.4% |
| **CLIP Single Prompt** *(Ablation)* | **70.0%** *(7/10)* | **38.9%** *(7/18)* | Sót ca góc cao (`000000045596`) |
| **CLIP Prompt Ensembling** *(Proposed)* | **80.0%** *(8/10)* | **44.4%** *(8/18)* | **Gấp ~2x Baseline** cả Precision & Recall |

---

## 3. Bằng chứng Trực quan (Top-10 Verified)

<div class="grid-2">
  <div class="img-box">
    <img src="evidence/contact_sheet_baseline.png" />
    <div class="caption">❌ Baseline (4/10): Rank #1 thuyền, #2 khán đài, #3 xe xúc xích</div>
  </div>
  <div class="img-box">
    <img src="evidence/contact_sheet_proposed.png" />
    <div class="caption">✅ Proposed CLIP (8/10): Đúng ngữ cảnh đường phố (#1–#6, #9–#10)</div>
  </div>
</div>

---

## 4. Phân tích lỗi & Bước tiếp theo

<div class="grid-2">
<div class="card-red">

### Ca sai của CLIP (False Positives)
* **Rank #7 (`000000540280`, `0.2942`):**  
  **Ô tản sáng studio chụp ảnh** trong nhà. CLIP bắt rất mạnh đặc trưng "tán ô sáng" nhưng **bỏ qua điều kiện có người**.
* **Rank #8 (`000000339823`, `0.2863`):**  
  Chân dung góc thấp trên nền trời xanh thuần, thiếu bằng chứng đường phố/vỉa hè.

</div>
<div class="card-green">

### Hướng khắc phục
* **Hybrid + Negative Prompting:**  
  Lọc điều kiện có `person` loại được ca `#7`, nhưng **Rank #11 (`000000161032`)** là người cầm ô **trong nhà** $\rightarrow$ Precision@10 vẫn **80%**. Cần thêm **Negative Prompt** (`"indoors"`, `"studio"`).
* **Mở rộng:** Dùng VLM / GroundingDINO kiểm tra quan hệ không gian & bối cảnh đường phố.

</div>
</div>
