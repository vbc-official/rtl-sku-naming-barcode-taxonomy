import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
