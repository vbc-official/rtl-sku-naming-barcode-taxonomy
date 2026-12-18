<#
.SYNOPSIS
PowerShell runner for standalone skill repository rtl-sku-naming-barcode-taxonomy.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/rtl-sku-naming-barcode-taxonomy'
)

$ErrorActionPreference = 'Stop'
$SkillId = '201'
$SkillSlug = 'rtl-sku-naming-barcode-taxonomy'
$RepoUrl = 'https://github.com/vbc-official/rtl-sku-naming-barcode-taxonomy.git'

$RequiredInputs = @(
    @{ Field = 'Danh mục sản phẩm hiện có'; Detail = 'File Excel/CSV chứa tên hàng, nhóm hàng, thương hiệu, đơn vị tính, nhà cung cấp và biến thể hiện tại.' },
    @{ Field = 'Cấu trúc biến thể (Variants)'; Detail = 'Các thuộc tính phân biệt như Màu sắc, Kích cỡ, Dung tích, Hương vị, Quy cách đóng gói (lẻ/lốc/thùng).' },
    @{ Field = 'Thiết bị & Phần mềm sử dụng'; Detail = 'Phần mềm POS/ERP/WMS đang dùng, giới hạn độ dài ký tự SKU, máy in tem (nhiệt/ribbon) và máy quét 1D/2D.' },
    @{ Field = 'Nhu cầu phân phối kênh bán'; Detail = 'Bán tại cửa hàng nội bộ, đưa vào siêu thị hiện đại (MT) hay xuất khẩu (để quyết định dùng Code 128 hay EAN-13 GS1).' }
)
$Checklist = @(
    'Bộ quy tắc đặt mã SKU (SKU Taxonomy Guideline) kèm bảng tra cứu mã viết tắt Ngành hàng - Màu sắc - Size.',
    'File Excel Master Data đã chuẩn hóa SKU mới, Barcode, Đơn vị tính và bảng quy đổi UOM.',
    'Mẫu thiết kế tem nhãn mã vạch chuẩn kích thước (ví dụ 35x22mm hoặc 50x30mm) đã test quét thực tế.',
    'Quy trình cấp phát và khóa mã SKU mới trên hệ thống POS/ERP.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Chuẩn hóa quy tắc đặt mã SKU, biến thể và mã vạch Barcode/EAN-13'
            Category = 'Bán lẻ, POS, Kho vận & Chuỗi cung ứng'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
