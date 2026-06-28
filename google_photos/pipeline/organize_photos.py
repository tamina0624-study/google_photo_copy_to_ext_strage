import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

import shutil
import json
import re
import unicodedata
import zipfile
from pathlib import Path
from datetime import datetime
from playsound import playsound
import photo_properties


def process_images_in_folder(folder_path, output_folder):
    """フォルダ内の全画像を処理（GIF以外）"""
    for root, _, files in os.walk(folder_path):
        for file in files:
            image_path = os.path.join(root, file)

            if image_path.lower().endswith(('.json', '.ini', '.gif')):
                continue

            print(image_path)
            win_def_props = photo_properties.get_basic_file_properties(image_path)
            win_props = photo_properties.get_windows_extended_properties(image_path)
            year = "2000"
            month = "01"
            dest_dir = ""
            filename = win_def_props["ファイル名"]

            dir_path_tmp = Path(image_path)
            dir_path = dir_path_tmp.parent
            filename2 = dir_path_tmp.stem
            _, ext = os.path.splitext(dir_path_tmp)
            parent_folder_name = dir_path_tmp.parent.name

            if '撮影日時' in win_props:
                datetime_tmp = win_props["撮影日時"]
                datetime_tmp2 = datetime_tmp.split('/')
                year = datetime_tmp2[0]
                month = datetime_tmp2[1]
                dest_dir = output_folder + "/" + year + month + "__"
                dt = datetime.strptime(datetime_tmp, "%Y/%m/%d %H:%M:%S JST")
                photo_properties.set_creation_time(image_path, dt.isoformat())
                print(image_path)
                print(datetime_tmp)
            elif 'メディアの作成日時' in win_props:
                datetime_tmp = win_props["メディアの作成日時"]
                datetime_tmp2 = datetime_tmp.split('/')
                year = datetime_tmp2[0]
                month = datetime_tmp2[1]
                dest_dir = output_folder + "/" + year + month + "__"
                dt = datetime.strptime(datetime_tmp, "%Y/%m/%d %H:%M:%S JST")
                photo_properties.set_creation_time(image_path, dt.isoformat())
                print(image_path)
                print(datetime_tmp)
            else:
                try:
                    json_files = list(dir_path.glob(f"{filename2}*{ext}*.json"))
                    if len(json_files) == 0:
                        json_files = list(dir_path.glob(f"{filename2}*.json"))
                    if len(json_files) > 1:
                        raise ValueError("メタファイルの候補が複数見つかりました")
                    if len(json_files) == 0:
                        raise ValueError("メタファイルが見つかりませんでした")

                    with open(json_files[0], 'r') as f:
                        json_load = json.load(f)
                    utc_datetime = json_load["photoTakenTime"]["formatted"]

                    jst_time = photo_properties.convert_utc_to_jst(utc_datetime)
                    dt = datetime.strptime(jst_time, "%Y/%m/%d %H:%M:%S JST")

                    photo_properties.update_system_photo_date_taken(image_path, "System.Photo.DateTaken", dt)
                    datetime_tmp2 = jst_time.split('/')
                    year = datetime_tmp2[0]
                    month = datetime_tmp2[1]
                    dest_dir = output_folder + "/" + year + month + "__"

                    print(image_path)
                    print(jst_time)
                except Exception as e:
                    print(image_path)
                    print(f"エラーが発生しました: {str(e)}")
                    dest_dir = output_folder + "/unknown/" + parent_folder_name

            dest_dir = unicodedata.normalize('NFKC', dest_dir.strip())
            dest_dir = re.sub(r'[‎‏​‌‍⁠]', '', dest_dir)

            if not os.path.exists(dest_dir):
                os.makedirs(dest_dir)

            shutil.move(image_path, dest_dir + "/" + filename)


def extrac_ZipFile(zip_path, extract_folder):
    zip_path_tmp = Path(zip_path)
    filename = zip_path_tmp.stem
    os.makedirs(extract_folder + "/" + filename, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_folder + "/" + filename)
    print(f"{zip_path} を {extract_folder} に解凍しました。")


if __name__ == "__main__":
    _base = Path(__file__).parent.parent.parent / "data"
    zip_folder = str(_base / "google_tmp")
    photo_folder = str(_base / "google_tmp" / "work" / "picture")
    output_folder = str(_base / "google_tmp" / "work" / "output")
    _finish_sound = str(Path(__file__).parent.parent / "assets" / "finish.mp3")

    file_list = [f for f in os.listdir(zip_folder) if os.path.isfile(os.path.join(zip_folder, f))]

    for file_name in file_list:
        extrac_ZipFile(zip_folder + "/" + file_name, photo_folder)
        process_images_in_folder(photo_folder, output_folder)

    process_images_in_folder(photo_folder, output_folder)

    playsound(_finish_sound)
    playsound(_finish_sound)
    playsound(_finish_sound)
