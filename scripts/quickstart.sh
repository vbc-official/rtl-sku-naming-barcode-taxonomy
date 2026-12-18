#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="201"
SKILL_SLUG="rtl-sku-naming-barcode-taxonomy"
REPO_URL="https://github.com/vbc-official/rtl-sku-naming-barcode-taxonomy.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Danh mục sản phẩm hiện có" "File Excel/CSV chứa tên hàng, nhóm hàng, thương hiệu, đơn vị tính, nhà cung cấp và biến thể hiện tại."
  printf '  - %s: %s\n' "Cấu trúc biến thể (Variants)" "Các thuộc tính phân biệt như Màu sắc, Kích cỡ, Dung tích, Hương vị, Quy cách đóng gói (lẻ/lốc/thùng)."
  printf '  - %s: %s\n' "Thiết bị & Phần mềm sử dụng" "Phần mềm POS/ERP/WMS đang dùng, giới hạn độ dài ký tự SKU, máy in tem (nhiệt/ribbon) và máy quét 1D/2D."
  printf '  - %s: %s\n' "Nhu cầu phân phối kênh bán" "Bán tại cửa hàng nội bộ, đưa vào siêu thị hiện đại (MT) hay xuất khẩu (để quyết định dùng Code 128 hay EAN-13 GS1)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bộ quy tắc đặt mã SKU (SKU Taxonomy Guideline) kèm bảng tra cứu mã viết tắt Ngành hàng - Màu sắc - Size."
  printf '%s\n' "2. [ ] File Excel Master Data đã chuẩn hóa SKU mới, Barcode, Đơn vị tính và bảng quy đổi UOM."
  printf '%s\n' "3. [ ] Mẫu thiết kế tem nhãn mã vạch chuẩn kích thước (ví dụ 35x22mm hoặc 50x30mm) đã test quét thực tế."
  printf '%s\n' "4. [ ] Quy trình cấp phát và khóa mã SKU mới trên hệ thống POS/ERP."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
