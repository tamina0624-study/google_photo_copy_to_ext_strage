import os
import json
import requests
from urllib.parse import urlparse, parse_qs
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
import time
import subprocess
import shutil
from pathlib import Path

DOWNLOADS_DIR = Path.home() / "Downloads"

def download_file_edge(url, temp_filename):

  filename=extract_filename_from_url(url)
  file_path=str(DOWNLOADS_DIR / filename)

  if os.path.exists(file_path):
    return

  result = subprocess.run(["msedge", url], capture_output=True, text=True)
  # ダウンロード完了まで待機（ここは要調整）
  start_time = time.time()
  timeout = 600
  
  while not os.path.exists(file_path):
    if time.time() - start_time > timeout:
        print("タイムアウトしました。ファイルは見つかりませんでした。")
        break
    time.sleep(1)


def download_file(url, temp_filename):
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(temp_filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

def extract_filename_from_url(url):
    # パス部分を解析してファイル名を取り出す
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    return filename

def main():
    _base = Path(__file__).parent.parent.parent
    config_file = str(_base / "data" / "downlod_list.txt")
    destination_dir = str(_base / "data" / "google_tmp")

    with open(config_file, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() == "":
                continue  # 空行スキップ
            try:
                download_url=line
                filename=extract_filename_from_url(download_url)
                download_file_edge(download_url,filename)

                source_path = str(DOWNLOADS_DIR / filename)
                dst_path=destination_dir+"/"+filename
                #os.replace(source_path,dst_path )
                shutil.move(source_path , dst_path)
                print(f"Saved to: {dst_path}\n")
            except ValueError:
                print(f"無効な行です: {line.strip()}")


if __name__ == "__main__":
    main()

