from typing import Dict, Optional
import win32file
import win32com.client
from datetime import datetime
import pythoncom
from win32com.propsys import propsys, pscon
from pathlib import Path
import os
import time
import platform
import pytz
import pywintypes


def safe_format_time(timestamp: float, label: str) -> str:
    try:
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(timestamp))
    except (OSError, ValueError, OverflowError) as e:
        print(f"警告: {label}の変換に失敗しました: {e}")
        return "N/A (無効な日時)"


def get_basic_file_properties(file_path: str) -> Optional[Dict[str, str]]:
    """OSが提供する基本ファイルプロパティを取得"""
    if not os.path.exists(file_path):
        return None
    try:
        stat = os.stat(file_path)
        return {
            "ファイル名": os.path.basename(file_path),
            "ファイルサイズ (bytes)": stat.st_size,
            "絶対パス": os.path.abspath(file_path),
            "作成日時 (ctime)": safe_format_time(stat.st_ctime, "ctime"),
            "最終更新日時 (mtime)": safe_format_time(stat.st_mtime, "mtime"),
            "最終アクセス日時 (atime)": safe_format_time(stat.st_atime, "atime"),
            "読み取り専用": os.access(file_path, os.W_OK) is False,
        }
    except Exception as e:
        print(f"ファイルプロパティの取得エラー ({file_path}): {e}")
        return {"ファイル名": os.path.basename(file_path), "エラー": str(e)}


def get_exif_metadata(file_path: str) -> Optional[Dict[str, str]]:
    """Exifメタデータを取得（exiftoolを使用）"""
    try:
        import subprocess
        import json
        result = subprocess.run(
            ["exiftool", "-j", file_path],
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(result.stdout)[0]
    except Exception as e:
        print(f"EXIF取得エラー: {e}")
        return None


def get_windows_extended_properties(file_path: str) -> Optional[Dict[str, str]]:
    """Windowsの拡張ファイルプロパティを取得"""
    if platform.system() != "Windows":
        return None
    try:
        shell = win32com.client.Dispatch("Shell.Application")
        folder = shell.NameSpace(os.path.dirname(file_path))
        item = folder.ParseName(os.path.basename(file_path))

        if item is None:
            print(f"警告: ファイルが見つかりません: {file_path}")
            return {}

        props = {}
        for i in range(300):
            try:
                prop_name = folder.GetDetailsOf(None, i)
                prop_value = folder.GetDetailsOf(item, i)
                if prop_name and prop_value:
                    props[prop_name] = prop_value
            except Exception:
                continue
        return props
    except Exception as e:
        print(f"Windows拡張プロパティ取得エラー: {e}")
        return {}


def get_exif_data(image_path):
    """画像からEXIFデータを取得"""
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS
        image = Image.open(image_path)
        exif_data = image._getexif()
        if exif_data is not None:
            return {TAGS.get(tag, tag): value for tag, value in exif_data.items()}
    except (IOError, AttributeError, KeyError, IndexError) as e:
        print(f"エラーが発生しました: {e}")
    return None


def get_original_datetime(exif_data):
    """EXIFデータから撮影日時を取得"""
    if not exif_data:
        return None
    for tag in ('DateTimeOriginal', 'DateTimeDigitized', 'DateTime'):
        if tag in exif_data:
            try:
                return datetime.strptime(exif_data[tag], "%Y:%m:%d %H:%M:%S")
            except (ValueError, TypeError) as e:
                print(f"日時の解析に失敗しました ({tag}: {exif_data[tag]}): {e}")
    return None


def convert_utc_to_jst(utc_time_str: str) -> str:
    """UTC時刻文字列（"%Y/%m/%d %H:%M:%S UTC"）をJST文字列に変換"""
    utc_time = datetime.strptime(utc_time_str, "%Y/%m/%d %H:%M:%S UTC")
    utc_time = utc_time.replace(tzinfo=pytz.UTC)
    jst_time = utc_time.astimezone(pytz.timezone("Asia/Tokyo"))
    return jst_time.strftime("%Y/%m/%d %H:%M:%S JST")


def update_system_photo_date_taken(filepath_tmp, propName, new_datetime):
    """WindowsのSystem.Photo.DateTakenを変更する（.jpg, .jpegなど）"""
    try:
        os.chmod(filepath_tmp, 0o666)
    except Exception as e:
        print(f"パーミッション変更エラー: {e}")

    filepath = Path(filepath_tmp)
    pythoncom.CoInitialize()

    try:
        shell = win32com.client.Dispatch("Shell.Application")
        folder = shell.NameSpace(str(filepath.parent))
        folder.ParseName(filepath.name)
        set_creation_time(filepath_tmp, new_datetime.isoformat())
    except Exception as e:
        print(f"作成日時設定エラー: {e}")

    try:
        print(f"ファイルパス: {str(filepath)}")
        props = propsys.SHGetPropertyStoreFromParsingName(str(filepath), None, 0)
        propkey = pscon.PKEY_Photo_DateTaken
        props.SetValue(propkey, propsys.PROPVARIANTType(new_datetime.isoformat()))
        props.Commit()
        print(f"System.Photo.DateTaken を {new_datetime} に変更しました。")
    except Exception as e:
        print(f"DateTaken設定エラー: {e}")


def set_creation_time(filepath, create_datetime):
    """指定されたファイルの作成日時を変更する"""
    try:
        if not os.path.exists(filepath):
            print(f"❌ {filepath} は存在しません")
            return

        create_time = datetime.strptime(create_datetime, "%Y-%m-%dT%H:%M:%S")
        create_time = pywintypes.Time(create_time)

        handle = win32file.CreateFile(
            filepath,
            win32file.GENERIC_WRITE,
            0,
            None,
            win32file.OPEN_EXISTING,
            win32file.FILE_ATTRIBUTE_NORMAL,
            None,
        )

        if handle is None:
            print("❌ ファイルのハンドルを取得できませんでした")
            return

        win32file.SetFileTime(handle, create_time, create_time, create_time)
        print(f"✅ {filepath} の作成日時を変更しました: {create_datetime}")
        handle.close()
    except Exception as e:
        print(f"❌ 作成日時変更エラー: {e}")
