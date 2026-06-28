import os
from pathlib import Path

def load_file_mapping(config_path):
    mapping = {}
    with open(config_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip() == "":
                continue  # 空行スキップ
            try:
                dir_path_tmp = Path(line)
                filename_old=dir_path_tmp.stem
                filename_new=dir_path_tmp.name

                old_name, new_name = [filename_old,filename_new]
                mapping[old_name.strip()] = new_name.strip()
            except ValueError:
                print(f"無効な行です: {line.strip()}")
    return mapping

def rename_files_recursively(folder_path, file_mapping):
    folder = Path(folder_path)
    if not folder.exists() or not folder.is_dir():
        print(f"フォルダが存在しません: {folder}")
        return

    found_files = {file.name: file for file in folder.rglob('*') if file.is_file()}

    for old_name, new_name in file_mapping.items():
        if old_name in found_files:
            old_file_path = found_files[old_name]
            new_file_path = old_file_path.with_name(new_name)

            if new_file_path.exists():
                print(f"⚠️ 既に同名のファイルが存在します: {new_file_path}")
                continue

            try:
                old_file_path.rename(new_file_path)
                print(f"✅ リネーム成功: {old_file_path} → {new_file_path}")
            except Exception as e:
                print(f"❌ リネーム失敗: {old_file_path} → {new_file_path}：{e}")
        else:
            print(f"⚠️ ファイルが見つかりません: {old_name}")


# 使い方
_script_dir = Path(__file__).parent
config_file = str(_script_dir / "file_list.txt")       # ファイル名の一覧
target_folder = str(_script_dir / "output")            # 検索＆リネーム対象のフォルダ

file_map = load_file_mapping(config_file)
rename_files_recursively(target_folder, file_map)
