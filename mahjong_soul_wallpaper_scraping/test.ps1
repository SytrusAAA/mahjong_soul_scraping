$file = Convert-Path edit.xlsm
$excel = $null

try {
    $excel = New-Object -ComObject Excel.Application
    $book = $excel.Workbooks.Open($file)

#    $target = "Module1.Hello"   # ‚±‚Á‚¿‚Å‚à‚¢‚¯‚é
    $target = "csv_convert_to_make_bat"
    $excel.Run($target)

    $book.Close()
} finally {
    $excel.Quit()
}