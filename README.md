# Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13

> **Nhóm chuyên môn:** Bán lẻ, POS, Kho vận & Chuỗi cung ứng | **Kho độc lập:** `vbc-official/rtl-sku-naming-barcode-taxonomy` | **Giấy phép:** MIT

Thiết kế hệ thống đặt mã SKU phân cấp theo ngành hàng, thương hiệu, thuộc tính biến thể (size, màu sắc) và chuẩn hóa mã vạch Barcode nội bộ hoặc EAN-13 (đầu số 893) giúp đồng bộ POS, kho vận và sàn TMĐT.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Doanh nghiệp bán lẻ hoặc phân phối có hàng trăm đến hàng chục nghìn mã hàng bị trùng lặp, đặt mã tùy hứng khó tìm kiếm.
- Cần chuẩn hóa danh mục SKU trước khi triển khai phần mềm POS, WMS, ERP hoặc đồng bộ đa sàn TMĐT.
- Cần đăng ký và in tem mã vạch EAN-13 chuẩn GS1 Việt Nam (đầu số 893) hoặc mã vạch nội bộ Code 128 cho sản phẩm tự sản xuất/đóng gói.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `rtl-sku-naming-barcode-taxonomy` để thực hiện: Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Tiêu chuẩn quốc gia TCVN 6749 (tương đương ISO/IEC 15420) và quy chuẩn mã số mã vạch GS1 Việt Nam (đầu mã quốc gia 893).
- Nghị định 74/2018/NĐ-CP và Nghị định 13/2022/NĐ-CP về quản lý, sử dụng mã số, mã vạch tại Việt Nam.
- Quy định về ghi nhãn hàng hóa (Nghị định 43/2017/NĐ-CP và Nghị định 111/2021/NĐ-CP) gắn liền với thông tin truy xuất trên tem nhãn phụ và mã vạch.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Danh mục sản phẩm hiện có** | File Excel/CSV chứa tên hàng, nhóm hàng, thương hiệu, đơn vị tính, nhà cung cấp và biến thể hiện tại. |
| **Cấu trúc biến thể (Variants)** | Các thuộc tính phân biệt như Màu sắc, Kích cỡ, Dung tích, Hương vị, Quy cách đóng gói (lẻ/lốc/thùng). |
| **Thiết bị & Phần mềm sử dụng** | Phần mềm POS/ERP/WMS đang dùng, giới hạn độ dài ký tự SKU, máy in tem (nhiệt/ribbon) và máy quét 1D/2D. |
| **Nhu cầu phân phối kênh bán** | Bán tại cửa hàng nội bộ, đưa vào siêu thị hiện đại (MT) hay xuất khẩu (để quyết định dùng Code 128 hay EAN-13 GS1). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Danh mục sản phẩm hiện có": "<File Excel/CSV chứa tên hàng, nhóm hàng, thương >",
  "Cấu trúc biến thể (Variants)": "<Các thuộc tính phân biệt như Màu sắc, Kích cỡ, D>",
  "Thiết bị & Phần mềm sử dụng": "<Phần mềm POS/ERP/WMS đang dùng, giới hạn độ dài >",
  "Nhu cầu phân phối kênh bán": "<Bán tại cửa hàng nội bộ, đưa vào siêu thị hiện đ>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Kiểm toán danh mục cũ và thiết kế cây phân cấp ngành hàng
  - Rà soát toàn bộ danh mục hiện tại để phát hiện mã trùng, mã rác, sản phẩm ngừng kinh doanh và các biến thể đang tách thành sản phẩm độc lập sai quy tắc.
  - Xây dựng cây danh mục tối đa 3-4 cấp (Ngành hàng - Nhóm hàng - Dòng sản phẩm) với bộ mã viết tắt 2-3 ký tự không dấu, dễ nhớ.

### Bước 2: Thiết lập công thức cấu trúc mã SKU chuẩn
  - Quy định cấu trúc cố định độ dài từ 10-16 ký tự (ví dụ: [NHOM]-[THUONGHIEU]-[MASO]-[MAU]-[SIZE]), chỉ dùng chữ in hoa A-Z, số 0-9 và dấu gạch ngang `-`.
  - Loại bỏ hoàn toàn các ký tự dễ gây nhầm lẫn khi đọc bằng mắt thường (như O/0, I/1/L) và cấm dùng khoảng trắng hoặc ký tự đặc biệt (`/`, `*`, `&`).

### Bước 3: Phân tách quy tắc SKU đơn lẻ, biến thể và Combo/Thùng
  - Quy định mỗi biến thể (màu, size) bắt buộc có một SKU riêng biệt để theo dõi tồn kho chính xác.
  - Thiết lập hậu tố phân biệt đơn vị quy đổi (ví dụ: `-PCS` cho cái lẻ, `-BOX6` cho hộp 6 cái, `-CB01` cho combo khuyến mãi) gắn với bảng quy đổi UOM.

### Bước 4: Chuẩn hóa mã vạch Barcode (EAN-13 hoặc Code 128)
  - Nếu dùng mã vạch hãng (Manufacturer Barcode), quét đối chiếu tránh trùng mã giữa các nhà cung cấp khác nhau.
  - Nếu tự in tem nội bộ, dùng chuẩn Code 128 (hỗ trợ cả chữ và số trùng với SKU) hoặc tính số kiểm tra (Check Digit) cho chuẩn EAN-13 nếu đã đăng ký dải mã tại GS1 Việt Nam.

### Bước 5: Thiết kế mẫu tem nhãn, ánh xạ dữ liệu và ban hành SOP
  - Thiết kế layout tem nhãn chuẩn (Mã vạch sắc nét, SKU, Tên rút gọn, Giá bán/ĐVT) đảm bảo vùng tĩnh (Quiet Zone) để máy quét đọc dưới 0.5 giây.
  - Lập bảng ánh xạ (Mapping Table) giữa SKU cũ - SKU mới - Barcode để import vào POS/WMS và ban hành quy trình cấp mã mới cho bộ phận Mua hàng/Kho.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Thuật toán tính số kiểm tra (Check Digit - vị trí thứ 13) của EAN-13: Cộng các chữ số ở vị trí lẻ (1,3,5,7,9,11) nhân 1; cộng các chữ số ở vị trí chẵn (2,4,6,8,10,12) nhân 3; lấy tổng chia 10 lấy phần dư R; nếu R = 0 thì Check Digit = 0, ngược lại Check Digit = 10 - R.
- Quy tắc bất biến SKU: Một SKU chỉ đại diện cho duy nhất một sản phẩm vật lý ở một mức biến thể cụ thể; tuyệt đối không tái sử dụng mã SKU của hàng đã ngừng kinh doanh cho sản phẩm mới.
- Quy tắc đặt mã không chứa thông tin biến động: Không đưa giá bán, tên nhà cung cấp (nếu có thể đổi NCC) hoặc năm nhập kho vào chuỗi ký tự cốt lõi của SKU.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Đặt mã SKU bằng tên viết tắt tự do quá dài hoặc có dấu tiếng Việt khiến phần mềm POS/sàn TMĐT báo lỗi hoặc bị cắt cụt khi in tem.
- [!] Dùng chung một mã SKU cho nhiều màu sắc hoặc nhiều size khác nhau dẫn đến âm kho biến thể này nhưng dư kho biến thể kia.
- [!] In tem mã vạch quá sát mép giấy (mất Quiet Zone) hoặc độ tương phản kém khiến máy quét laser không đọc được khi thu ngân thanh toán giờ cao điểm.

### Checklist đầu ra bắt buộc
- [ ] Bộ quy tắc đặt mã SKU (SKU Taxonomy Guideline) kèm bảng tra cứu mã viết tắt Ngành hàng - Màu sắc - Size.
- [ ] File Excel Master Data đã chuẩn hóa SKU mới, Barcode, Đơn vị tính và bảng quy đổi UOM.
- [ ] Mẫu thiết kế tem nhãn mã vạch chuẩn kích thước (ví dụ 35x22mm hoặc 50x30mm) đã test quét thực tế.
- [ ] Quy trình cấp phát và khóa mã SKU mới trên hệ thống POS/ERP.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/rtl-sku-naming-barcode-taxonomy.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\rtl-sku-naming-barcode-taxonomy` (Windows) hoặc `~/.gemini/config/plugins/rtl-sku-naming-barcode-taxonomy` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/rtl-sku-naming-barcode-taxonomy/` vào `.agents/skills/rtl-sku-naming-barcode-taxonomy` hoặc `.claude/skills/rtl-sku-naming-barcode-taxonomy`.

### Cấu trúc tệp trong Repository
```text
rtl-sku-naming-barcode-taxonomy/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/rtl-sku-naming-barcode-taxonomy/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
