import os
import shutil
import unicodedata
import re
from pathlib import Path

# 想定される正しいフォルダ名
correct_folder_name = "202404__"
current_dir = os.getcwd()

# 現在のディレクトリ内のフォルダ一覧を取得
for name in os.listdir():
    # フォルダで、かつ見た目が正しい名前と似ているが、完全一致していないものを検出
    correct_folder_name=unicodedata.normalize('NFKC', name.strip())
    correct_folder_name = re.sub(r'[\u200e\u200f\u200b\u200c\u200d\u2060]', '', correct_folder_name)
    
    if name == correct_folder_name:
        continue
    
    target_dir=str(Path(current_dir+"/"+correct_folder_name))
    
    if not os.path.exists(correct_folder_name):
        print(target_dir)
        print("フォルダがありませんでした。")
        os.makedirs(target_dir)
        
    
    if name != correct_folder_name:
        # 見た目が同じかを判定（normalizeして比較する）
        if 1:
            print(f"Found similar folder: {name}")
            print(repr(name))
            
            # フォルダ内のファイルを正しいフォルダに移動
            for item in os.listdir(name):
                src = os.path.join(name, item)
                #dst = os.path.join(correct_folder_name, item)
                #print(f"Moving {src} -> {dst}")
                #shutil.move(src, dst)

            # 空になった変なフォルダを削除
            shutil.rmtree(name)
            print(f"Deleted folder: {name}")
