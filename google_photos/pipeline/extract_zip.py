import os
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

    file_list = [f for f in os.listdir(zip_folder) if os.path.isfile(os.path.join(zip_folder, f))]

    for file_name in file_list:
      extrac_ZipFile(zip_folder+"/"+file_name,photo_folder)

    playsound(_finish_sound)
    playsound(_finish_sound)
    playsound(_finish_sound)


