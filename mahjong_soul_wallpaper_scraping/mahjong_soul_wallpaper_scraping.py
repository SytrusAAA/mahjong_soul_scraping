import chromedriver_binary # nopa
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from PIL import Image
import csv
import time
import os
import urllib.request

# WebDriver のオプションを設定する
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")

# 最新のchromeドライバーをインストール&起動
driver = webdriver.Chrome()

# 「雀魂公式壁紙」のWebページにアクセス
url = "https://mahjongsoul.com/wallpapers"
driver.get(url=url)

# 初回ページロード待機
time.sleep(6)

# 1ページあたりの壁紙表示枚数（9枚）を定義
DISPLAY_IMGS = 9

# CSVのファイルNo用カウンター
no = 1

# 最大ページ数を取得
# str形式で取得
str_maxpage = driver.execute_script('''
        let maxpage = Array.from(document.querySelectorAll(".ant-pagination-item"))[Array.from(document.querySelectorAll(".ant-pagination-item")).length-1].textContent;
        return maxpage;
    ''')

# intへ変換
int_maxpage = int(str_maxpage)

# 最大ページ数チェック用
print("最大ページ数:"+str_maxpage)

# csvのファイル存在チェックと削除
file_path = 'mahjong_soul_wallpaper.csv'
print(os.path.isfile(file_path))
if os.path.isfile(file_path):
    os.remove(file_path)
# csv のヘッダ（列名）
header = [
['No.','title','filename']
]
# csv ファイルを新規作成する。
with open("mahjong_soul_wallpaper.csv", mode="a", newline='', encoding='utf-8_sig') as f:
    # csv writer を取得する。
    writer = csv.writer(f)
    # ヘッダ（列名）を設定する。
    writer.writerows(header)

# ページ送り関数
def nextpage(driver):
    driver.execute_script('''
        document.querySelector(".ant-pagination-next").click();
    ''')
    time.sleep(6)
    # 確認用（表示ページの1番目のタイトルで確認）
    check = driver.execute_script('''
        let check = document.querySelector('div.wallpapers-title').textContent;
        return check;
    ''')
    print(check)

# csv に書き出す用の関数
def export_to_csv(no,filename,url):
    with open('mahjong_soul_wallpaper.csv', 'a', encoding='utf-8_sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([no,filename,url])

# 保存先フォルダ作成関数
def my_makedirs(path):
    if not os.path.isdir(path):
        os.makedirs(path)

# 画像ダウンロード関数
def download_file(url, dst_path):
    with urllib.request.urlopen(url) as web_file:
        with open(dst_path, 'wb') as local_file:
            local_file.write(web_file.read())

# 保存先を指定してURLのファイル名で保存
def download_file_to_dir(url, dst_dir):
    download_file(url, os.path.join(dst_dir, os.path.basename(url)))            

# ファイル種別判定関数
def file_extension(url):
    if '.png' in url:
        return ".png"
    else:
        return ".jpeg"
    
# 保存先フォルダ作成
dst_dir = "images"
my_makedirs(dst_dir)

# 1ページ目から最終ページ（forの終了値は未満となるためint_maxpageに+1）まで
for i in range(1,int_maxpage+1):
    # 現在のページ
    print("現在のページ:"+str(i))

        # 表示ページの壁紙1枚目から9枚目（forの終了値は未満となるためDISPLAY_IMGSに+1）まで
    for j in range(1,DISPLAY_IMGS+1):
        # 現在何枚目?
        print("現在の壁紙:"+str(j))

        # 表示ページの壁紙が存在しなかった場合にtry文
        try:
            # 壁紙のファイル名のXPathを取得
            xpath_filename = "/html/body/div/div/div[3]/div[1]/div[1]/div["+str(j)+"]/div/div/span"

            # 壁紙の画像urlのXPathを取得
            xpath_url = "/html/body/div/div/div[3]/div[1]/div[1]/div["+str(j)+"]/div/img"
        except Exception:
            break

        # ファイル名のWeb要素を取得
        element_filename = driver.find_element(by=By.XPATH, value=xpath_filename)

        # 画像のWeb要素を取得
        element_url = driver.find_element(by=By.XPATH, value=xpath_url)

        # Web上の画像ファイル名を取得
        img_filename = element_filename.get_attribute("textContent")

        # Web上の画像URLを取得
        img_url = element_url.get_attribute("src")

        # ファイル名確認用
        print(img_filename)

        # url確認用
        print(img_url)

        # 画像ダウンロード
        download_file_to_dir(img_url, dst_dir)
        
        # CSVエクスポート
        export_to_csv(no,img_filename,img_url)

        # ファイルNoをインクリメント
        no = no + 1
    # 次のページへ移動
    nextpage(driver)