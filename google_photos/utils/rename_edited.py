import os
from pathlib import Path
from playsound import playsound

def process_images_in_folder(folder_path):
    """フォルダ内の全画像を処理"""
    for root, _, files in os.walk(folder_path):
        for file in files:
            image_path = os.path.join(root, file)
            
            if image_path.lower().endswith('.json'):
              continue

            if image_path.lower().endswith('.ini'):
              continue

            print(image_path)
            target_path = Path(image_path)
            
            directory = target_path.parent
            
            filename = target_path.name
            new_filename = filename.replace("編集済み", "edit")

            old_path = os.path.join(directory, filename)
            new_path = os.path.join(directory, new_filename)
            
            os.rename(old_path, new_path)
            print(f"Renamed: {filename} -> {new_filename}")


if __name__ == "__main__":
    # 写真が保存されているフォルダを指定
    _base = Path(__file__).parent.parent.parent / "data"
    photo_folder = str(_base / "google_photo")
    _finish_sound = str(Path(__file__).parent.parent / "assets" / "finish.mp3")

    process_images_in_folder(photo_folder)

    playsound(_finish_sound)
    playsound(_finish_sound)
    playsound(_finish_sound)


