from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import UnexpectedAlertPresentException
from PIL import Image
import csv
import time
import os
import urllib.request

# WebDriver のオプションを設定する
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1920,1080")

# Chromeを起動（Selenium Managerがドライバを自動解決）
driver = webdriver.Chrome(options=options)

# 「雀魂公式壁紙」のWebページにアクセス
url = "https://mahjongsoul.com/wallpapers"
driver.get(url=url)

# ページネーション要素が描画されるまで最大20秒待機
wait = WebDriverWait(driver, 20)
wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".ant-pagination-item")))

# 最大ページ数を取得（str形式で取得）
str_maxpage = driver.execute_script('''
    const items = Array.from(document.querySelectorAll(".ant-pagination-item"));
    if (items.length === 0) return null;
    return items[items.length - 1].textContent.trim();
''')

if not str_maxpage:
    driver.quit()
    raise RuntimeError("最大ページ数（.ant-pagination-item）を取得できませんでした。")

# intへ変換
int_maxpage = int(str_maxpage)

# 1ページあたりの壁紙表示枚数（9枚）を定義
DISPLAY_IMGS = 9

# 最大ページ数チェック用
print("最大ページ数:" + str_maxpage)

# csvのファイル存在チェックと削除
file_path = 'mahjong_soul_wallpaper.csv'
print(os.path.isfile(file_path))
if os.path.isfile(file_path):
    os.remove(file_path)

# csv のヘッダ（列名）
header = [
    ['No.', 'title', 'filename']
]

# csv ファイルを新規作成する
with open("mahjong_soul_wallpaper.csv", mode="a", newline='', encoding='utf-8_sig') as f:
    writer = csv.writer(f)
    writer.writerows(header)

# アラートが出ている場合に閉じてテキストを返す関数
def dismiss_alert_if_present(driver):
    try:
        alert = driver.switch_to.alert
        alert_text = alert.text
        print(f"アラートを検知しました: {alert_text}")
        alert.accept()
        return alert_text
    except Exception:
        return None

# ページ送り関数
def nextpage(driver):
    driver.execute_script('''
        const nextBtn = document.querySelector(".ant-pagination-next");
        if (nextBtn) nextBtn.click();
    ''')
    time.sleep(6)

    # タイムアウト等のアラートが出ていたら閉じて待機
    alert_text = dismiss_alert_if_present(driver)
    if alert_text:
        time.sleep(4)
        dismiss_alert_if_present(driver)

    # 確認用（表示ページの1番目のタイトルで確認）
    check = driver.execute_script('''
        const el = document.querySelector('div.wallpapers-title');
        return el ? el.textContent : "";
    ''')
    print(check)

# csv に書き出す用の関数
def export_to_csv(no, filename, url):
    with open('mahjong_soul_wallpaper.csv', 'a', encoding='utf-8_sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([no, filename, url])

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

# CSVのファイルNo用カウンター
no = 1

try:
    # 1ページ目から最終ページまで
    for i in range(1, int_maxpage + 1):
        print("現在のページ:" + str(i))

        # 表示ページの壁紙1枚目から9枚目まで
        for j in range(1, DISPLAY_IMGS + 1):
            print("現在の壁紙:" + str(j))

            try:
                xpath_filename = "/html/body/div/div/div[3]/div[1]/div[1]/div[" + str(j) + "]/div/div/span"
                xpath_url = "/html/body/div/div/div[3]/div[1]/div[1]/div[" + str(j) + "]/div/img"

                element_filename = driver.find_element(by=By.XPATH, value=xpath_filename)
                element_url = driver.find_element(by=By.XPATH, value=xpath_url)
            except Exception:
                break

            img_filename = element_filename.get_attribute("textContent")
            img_url = element_url.get_attribute("src")

            print(img_filename)
            print(img_url)

            download_file_to_dir(img_url, dst_dir)
            export_to_csv(no, img_filename, img_url)

            no = no + 1

        # 最終ページ以外で次のページへ移動
        if i < int_maxpage:
            nextpage(driver)
finally:
    driver.quit()