#!/usr/bin/env python3
"""Python runner and input validator for rtl-sku-naming-barcode-taxonomy."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "201",
  "slug": "rtl-sku-naming-barcode-taxonomy",
  "title": "Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13",
  "description": "Thiết kế hệ thống đặt mã SKU phân cấp theo ngành hàng, thương hiệu, thuộc tính biến thể (size, màu sắc) và chuẩn hóa mã vạch Barcode nội bộ hoặc EAN-13 (đầu số 893) giúp đồng bộ POS, kho vận và sàn TMĐT.",
  "category": "Bán lẻ, POS, Kho vận & Chuỗi cung ứng",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Danh mục sản phẩm hiện có",
      "detail": "File Excel/CSV chứa tên hàng, nhóm hàng, thương hiệu, đơn vị tính, nhà cung cấp và biến thể hiện tại."
    },
    {
      "field": "Cấu trúc biến thể (Variants)",
      "detail": "Các thuộc tính phân biệt như Màu sắc, Kích cỡ, Dung tích, Hương vị, Quy cách đóng gói (lẻ/lốc/thùng)."
    },
    {
      "field": "Thiết bị & Phần mềm sử dụng",
      "detail": "Phần mềm POS/ERP/WMS đang dùng, giới hạn độ dài ký tự SKU, máy in tem (nhiệt/ribbon) và máy quét 1D/2D."
    },
    {
      "field": "Nhu cầu phân phối kênh bán",
      "detail": "Bán tại cửa hàng nội bộ, đưa vào siêu thị hiện đại (MT) hay xuất khẩu (để quyết định dùng Code 128 hay EAN-13 GS1)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Kiểm toán danh mục cũ và thiết kế cây phân cấp ngành hàng",
      "actions": [
        "Rà soát toàn bộ danh mục hiện tại để phát hiện mã trùng, mã rác, sản phẩm ngừng kinh doanh và các biến thể đang tách thành sản phẩm độc lập sai quy tắc.",
        "Xây dựng cây danh mục tối đa 3-4 cấp (Ngành hàng - Nhóm hàng - Dòng sản phẩm) với bộ mã viết tắt 2-3 ký tự không dấu, dễ nhớ."
      ]
    },
    {
      "stepTitle": "Thiết lập công thức cấu trúc mã SKU chuẩn",
      "actions": [
        "Quy định cấu trúc cố định độ dài từ 10-16 ký tự (ví dụ: [NHOM]-[THUONGHIEU]-[MASO]-[MAU]-[SIZE]), chỉ dùng chữ in hoa A-Z, số 0-9 và dấu gạch ngang `-`.",
        "Loại bỏ hoàn toàn các ký tự dễ gây nhầm lẫn khi đọc bằng mắt thường (như O/0, I/1/L) và cấm dùng khoảng trắng hoặc ký tự đặc biệt (`/`, `*`, `&`)."
      ]
    },
    {
      "stepTitle": "Phân tách quy tắc SKU đơn lẻ, biến thể và Combo/Thùng",
      "actions": [
        "Quy định mỗi biến thể (màu, size) bắt buộc có một SKU riêng biệt để theo dõi tồn kho chính xác.",
        "Thiết lập hậu tố phân biệt đơn vị quy đổi (ví dụ: `-PCS` cho cái lẻ, `-BOX6` cho hộp 6 cái, `-CB01` cho combo khuyến mãi) gắn với bảng quy đổi UOM."
      ]
    },
    {
      "stepTitle": "Chuẩn hóa mã vạch Barcode (EAN-13 hoặc Code 128)",
      "actions": [
        "Nếu dùng mã vạch hãng (Manufacturer Barcode), quét đối chiếu tránh trùng mã giữa các nhà cung cấp khác nhau.",
        "Nếu tự in tem nội bộ, dùng chuẩn Code 128 (hỗ trợ cả chữ và số trùng với SKU) hoặc tính số kiểm tra (Check Digit) cho chuẩn EAN-13 nếu đã đăng ký dải mã tại GS1 Việt Nam."
      ]
    },
    {
      "stepTitle": "Thiết kế mẫu tem nhãn, ánh xạ dữ liệu và ban hành SOP",
      "actions": [
        "Thiết kế layout tem nhãn chuẩn (Mã vạch sắc nét, SKU, Tên rút gọn, Giá bán/ĐVT) đảm bảo vùng tĩnh (Quiet Zone) để máy quét đọc dưới 0.5 giây.",
        "Lập bảng ánh xạ (Mapping Table) giữa SKU cũ - SKU mới - Barcode để import vào POS/WMS và ban hành quy trình cấp mã mới cho bộ phận Mua hàng/Kho."
      ]
    }
  ],
  "rules": [
    "Thuật toán tính số kiểm tra (Check Digit - vị trí thứ 13) của EAN-13: Cộng các chữ số ở vị trí lẻ (1,3,5,7,9,11) nhân 1; cộng các chữ số ở vị trí chẵn (2,4,6,8,10,12) nhân 3; lấy tổng chia 10 lấy phần dư R; nếu R = 0 thì Check Digit = 0, ngược lại Check Digit = 10 - R.",
    "Quy tắc bất biến SKU: Một SKU chỉ đại diện cho duy nhất một sản phẩm vật lý ở một mức biến thể cụ thể; tuyệt đối không tái sử dụng mã SKU của hàng đã ngừng kinh doanh cho sản phẩm mới.",
    "Quy tắc đặt mã không chứa thông tin biến động: Không đưa giá bán, tên nhà cung cấp (nếu có thể đổi NCC) hoặc năm nhập kho vào chuỗi ký tự cốt lõi của SKU."
  ],
  "pitfalls": [
    "Đặt mã SKU bằng tên viết tắt tự do quá dài hoặc có dấu tiếng Việt khiến phần mềm POS/sàn TMĐT báo lỗi hoặc bị cắt cụt khi in tem.",
    "Dùng chung một mã SKU cho nhiều màu sắc hoặc nhiều size khác nhau dẫn đến âm kho biến thể này nhưng dư kho biến thể kia.",
    "In tem mã vạch quá sát mép giấy (mất Quiet Zone) hoặc độ tương phản kém khiến máy quét laser không đọc được khi thu ngân thanh toán giờ cao điểm."
  ],
  "checklist": [
    "Bộ quy tắc đặt mã SKU (SKU Taxonomy Guideline) kèm bảng tra cứu mã viết tắt Ngành hàng - Màu sắc - Size.",
    "File Excel Master Data đã chuẩn hóa SKU mới, Barcode, Đơn vị tính và bảng quy đổi UOM.",
    "Mẫu thiết kế tem nhãn mã vạch chuẩn kích thước (ví dụ 35x22mm hoặc 50x30mm) đã test quét thực tế.",
    "Quy trình cấp phát và khóa mã SKU mới trên hệ thống POS/ERP."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
