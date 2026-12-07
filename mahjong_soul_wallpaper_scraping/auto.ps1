# スクリプトの配置フォルダを作業ディレクトリに固定（どこから実行しても相対パスがずれないようにする）
Set-Location $PSScriptRoot

# 1. 必要なPythonパッケージを事前チェック（未導入のみインストール）
$packages = @("selenium", "pillow")

foreach ($pkg in $packages) {
    python -m pip show $pkg > $null 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "$pkg が未インストールのためインストールします..." -ForegroundColor Yellow
        python -m pip install $pkg
        if ($LASTEXITCODE -ne 0) {
            Write-Error "$pkg のインストールに失敗しました。処理を中断します。"
            exit 1
        }
    } else {
        Write-Host "$pkg はインストール済みのためスキップします。" -ForegroundColor Green
    }
}

# 2. Python スクリプト実行（スクレイピング＆CSV出力）
python mahjong_soul_wallpaper_scraping.py
if ($LASTEXITCODE -ne 0) {
    Write-Error "Python スクリプトの実行中にエラーが発生しました。"
    exit 1
}

# 3. Excel マクロ実行（CSV転記 ＆ rename.bat 生成）
$excelPath = Join-Path $PSScriptRoot "edit.xlsm"
if (-not (Test-Path $excelPath)) {
    Write-Error "edit.xlsm が見つかりません: $excelPath"
    exit 1
}

$excel = $null
$book = $null

try {
    $excel = New-Object -ComObject Excel.Application
    $excel.Visible = $false
    $excel.DisplayAlerts = $false

    $book = $excel.Workbooks.Open($excelPath)

    # ブック名を明示してマクロを実行（0x800A9C68 回避）
    $target = "'$($book.Name)'!csv_convert_to_make_bat"
    $excel.Run($target)

    # マクロ内で保存していない場合は $true、マクロ内で保存・終了する構成なら重複操作に注意
    $book.Close($true)
} catch {
    Write-Error "Excel マクロの実行中にエラーが発生しました: $_"
    exit 1
} finally {
    if ($null -ne $book) {
        [System.Runtime.Interopservices.Marshal]::ReleaseComObject($book) | Out-Null
    }
    if ($null -ne $excel) {
        $excel.Quit()
        [System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

# 4. rename.bat の実行と完了待機
$batPath = Join-Path $PSScriptRoot "rename.bat"
if (-not (Test-Path $batPath)) {
    Write-Error "rename.bat が生成されていません: $batPath"
    exit 1
}

Start-Process -FilePath $batPath -WorkingDirectory $PSScriptRoot -Wait

# 5. 完了通知ポップアップ
$wsobj = New-Object -ComObject WScript.Shell
$null = $wsobj.Popup("実行完了", 0, "雀魂壁紙取得・リネーム", 64)