python mahjong_soul_wallpaper_scraping.py

$file = Convert-Path edit.xlsm
$excel = $null

try {
    $excel = New-Object -ComObject Excel.Application
    $book = $excel.Workbooks.Open($file)

#    $target = "Module1.Hello"   # Ç±Ç¡ÇøÇ≈Ç‡Ç¢ÇØÇÈ
    $target = "csv_convert_to_make_bat"
    $excel.Run($target)

    $book.Close()
} finally {
    $excel.Quit()
}

Start-Process .\rename.bat

$wsobj = new-object -comobject wscript.shell
$result = $wsobj.popup("é¿çsäÆóπ")