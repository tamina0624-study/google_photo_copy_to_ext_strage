import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'google_photos', 'lib'))

import shutil
import json
from pathlib import Path
from datetime import datetime
import pytz
import unicodedata
import re
import file_selector_gui as select_image_gui
import photo_properties
import global_params as globalParam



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
            
            dir_path_tmp = Path(image_path)
            dir_path=dir_path_tmp.parent
            filename2=dir_path_tmp.stem
            dammy, ext = os.path.splitext(dir_path_tmp)
            
            output_path=Path(output_folder)
            json_files = list(output_path.glob(f"**/{filename2}*"))
            json_files.insert(0,image_path)
            similar_filepath=select_image_gui.show_file_selector_gui(json_files)
            filename=dir_path_tmp.name
            
            global inputtedPhotoDateTime
            
            try:
              dt = datetime.strptime(globalParam.inputtedPhotoDateTime, "%Y/%m/%d %H:%M:%S")
              dt.strftime("%Y:%m:%d %H:%M:%S")
              photo_properties.update_system_photo_date_taken(image_path, "System.Photo.DateTaken",dt)

              datetime_tmp2=globalParam.inputtedPhotoDateTime.split('/')
              year=datetime_tmp2[0]
              month=datetime_tmp2[1]
              dest_dir=output_folder+"/"+year+month+"__"

              print(image_path)
              print(globalParam.inputtedPhotoDateTime)
            except Exception as e:
              print(image_path)
              print(f"エラーが発生しました: {str(e)}")

              dest_dir=output_folder+"/unknown"
            
            
            dest_dir=unicodedata.normalize('NFKC', dest_dir.strip())
            dest_dir = re.sub(r'[\u200e\u200f\u200b\u200c\u200d\u2060]', '', dest_dir)

            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)
                
            shutil.move(image_path, dest_dir+"/"+filename)


if __name__ == "__main__":
    # 写真が保存されているフォルダを指定
    _base = Path(__file__).parent.parent / "data" / "google_tmp" / "work" / "output"
    photo_folder = str(_base / "unknown")
    output_folder = str(_base)
    
    globalParam.output_folder=output_folder
    globalParam.photo_folder=photo_folder
    
    process_images_in_folder(photo_folder,output_folder)
    

