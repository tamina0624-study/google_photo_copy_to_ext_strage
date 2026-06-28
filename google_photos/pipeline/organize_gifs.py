import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

import shutil
import platform
import time
import subprocess
import json
from typing import Dict, Optional
import win32file
import win32con
import win32com.client
from datetime import datetime
import pytz
from typing import Optional
import pythoncom
from win32com.propsys import propsys, pscon
from win32com.shell import shellcon
from pathlib import Path
from playsound import playsound
import pywintypes
import zipfile
import re
import photo_properties
import unicodedata


def convert_utc_to_jst(utc_time_str):
    # UTC時間をパース
    utc_time = datetime.strptime(utc_time_str, "%Y/%m/%d %H:%M:%S UTC")
    
    # UTCタイムゾーンを設定
    utc_time = utc_time.replace(tzinfo=pytz.UTC)
    
    # JSTに変換
    jst_time = utc_time.astimezone(pytz.timezone("Asia/Tokyo"))
    
    # フォーマットを整えて返す
    return jst_time.strftime("%Y/%m/%d %H:%M:%S JST")


            
def process_images_in_folder(folder_path,output_folder):
    """フォルダ内の全画像を処理"""
    for root, _, files in os.walk(folder_path):
        for file in files:
            image_path = os.path.join(root, file)
            
            if image_path.lower().endswith('.json'):
              continue

            if image_path.lower().endswith('.ini'):
              continue

            if not image_path.lower().endswith('.gif'):
              continue

            
            print(image_path)
            win_def_props = photo_properties.get_basic_file_properties(image_path)
            win_props = photo_properties.get_windows_extended_properties(image_path)
            year="2000"
            month="01"
            dest_dir=""
            filename=win_def_props["ファイル名"]
            
            dir_path_tmp = Path(image_path)
            dir_path=dir_path_tmp.parent
            filename2=dir_path_tmp.stem
            dammy, ext = os.path.splitext(dir_path_tmp)
            parent_folder_name = dir_path_tmp.parent.name

            
            if '撮影日時' in win_props.keys():
                datetime_tmp=win_props["撮影日時"]
                datetime_tmp2=datetime_tmp.split('/')
                year=datetime_tmp2[0]
                month=datetime_tmp2[1]
                
                print(datetime_tmp)
                #2018/‎08/‎29 ‏‎16:03
                cleaned_str = re.sub(r"[^\d/: ]", "", datetime_tmp)
                dt = datetime.strptime(cleaned_str, "%Y/%m/%d %H:%M")
                photo_properties.set_creation_time(image_path, dt.isoformat())
                dest_dir=output_folder+"/"+year+month+"__"

                print(image_path)
                print(datetime_tmp)
            elif 'メディアの作成日時' in win_props.keys():
                datetime_tmp=win_props["メディアの作成日時"]
                datetime_tmp2=datetime_tmp.split('/')
                year=datetime_tmp2[0]
                month=datetime_tmp2[1]
                cleaned_str = re.sub(r"[^\d/: ]", "", datetime_tmp)
                dt = datetime.strptime(cleaned_str, "%Y/%m/%d %H:%M")
                photo_properties.set_creation_time(image_path, dt.isoformat())
                dest_dir=output_folder+"/"+year+month+"__"

                print(image_path)
                print(datetime_tmp)
            else:
               try:
                
                   #IMG_2982(1).HEIC
                   #IMG_2982.HEIC.supplemental-metadata(1).json
                   json_files = list(dir_path.glob(f"{filename2}*{ext}*.json"))

                   if len(json_files) == 0:
                     json_files = list(dir_path.glob(f"{filename2}*.json"))
                
                
                   if len(json_files)>1:
                     raise ValueError("メタファイルの候補が複数見つかりました")
                  
                   if len(json_files) == 0:
                     raise ValueError("メタファイルが見つかりませんでした")
                
                
                   json_file=json_files[0]
                
                   json_open = open(json_file, 'r')                    
                   json_load = json.load(json_open)
                   utc_datetime=json_load["photoTakenTime"]["formatted"]
                                
                   # JSTに変換
                   jst_time = convert_utc_to_jst(utc_datetime)
                   dt = datetime.strptime(jst_time, "%Y/%m/%d %H:%M:%S JST")
                   dt.strftime("%Y:%m:%d %H:%M:%S")
                
                   photo_properties.update_system_photo_date_taken(image_path, "System.Photo.DateTaken",dt)
                   datetime_tmp2=jst_time.split('/')
                   year=datetime_tmp2[0]
                   month=datetime_tmp2[1]
                   dest_dir=output_folder+"/"+year+month+"__"

                   print(image_path)
                   print(jst_time)

               except Exception as e:
                   print(image_path)
                   print(f"エラーが発生しました: {str(e)}")

                   dest_dir=output_folder+"/unknown/"+parent_folder_name
            
            dest_dir=unicodedata.normalize('NFKC', dest_dir.strip())
            dest_dir = re.sub(r'[\u200e\u200f\u200b\u200c\u200d\u2060]', '', dest_dir)

            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)
                
            shutil.move(image_path, dest_dir+"/"+filename)

def extrac_ZipFile(zip_path,extract_folder):
  zip_path_tmp = Path(zip_path)
  filename=zip_path_tmp.stem
  os.makedirs(extract_folder+"/"+filename, exist_ok=True)

  with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(extract_folder+"/"+filename)

  print(f"{zip_path} を {extract_folder} に解凍しました。")

if __name__ == "__main__":
    # 写真が保存されているフォルダを指定
    _base = Path(__file__).parent.parent.parent / "data"
    zip_folder = str(_base / "google_tmp")
    photo_folder = str(_base / "google_tmp" / "work" / "picture")
    output_folder = str(_base / "google_tmp" / "work" / "output")
    _finish_sound = str(Path(__file__).parent.parent / "assets" / "finish.mp3")

    process_images_in_folder(photo_folder,output_folder)

    playsound(_finish_sound)
    playsound(_finish_sound)
    playsound(_finish_sound)


