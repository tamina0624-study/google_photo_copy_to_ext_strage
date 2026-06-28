import ffmpeg
import subprocess
import os
from pathlib import Path

def get_rotation_metadata(video_path):
    """動画の回転情報（メタデータ）を取得"""
    try:
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
             '-show_entries', 'stream_tags=rotate',
             '-of', 'default=noprint_wrappers=1:nokey=1',
             video_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT
        )
        rotation = result.stdout.decode().strip()
        return int(rotation) if rotation else 0
    except Exception as e:
        print(f"メタデータ取得失敗: {e}")
        return 0

def correct_rotation(input_path, output_path):
    """動画を正しい向きで再エンコード"""
    rotation = get_rotation_metadata(input_path)
    print(f"検出された回転角度: {rotation}°")

    # 回転が不要な場合
    #if rotation == 0:
        #print("回転は不要です。コピー保存します。")
        #ffmpeg.input(input_path).output(output_path, c='copy').run()
        #return

    # 回転処理
    transpose_map = {
        0: 'transpose=1',   # 時計回り90°
        90: 'transpose=2',   # 時計回り90°
        180: 'transpose=0',  # 180°
        270: 'transpose=2'   # 反時計回り90°
    }

    rotation_map = {
        0: 'transpose=1',   # 時計回り90°
        90: 'transpose=2',   # 時計回り90°
        180: 'transpose=0',  # 180°
        270: 'transpose=2'   # 反時計回り90°
    }

    if rotation not in transpose_map:
        print(f"未対応の回転角度: {rotation}")
        return

    vf_filter = transpose_map[rotation]
    (
        ffmpeg
        .input(input_path)
        .output(output_path, vf=vf_filter, metadata='rotate=0')
        .run(overwrite_output=True)
    )
    print(f"回転済み動画を保存しました: {output_path}")

# 実行例
_data_dir = Path(__file__).parent.parent.parent / "data" / "video"
input_file = str(_data_dir / "IMG_0879.MP4")
output_file = str(_data_dir / "IMG_0879_2.MP4")
correct_rotation(input_file, output_file)
