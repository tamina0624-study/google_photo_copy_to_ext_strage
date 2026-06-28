import ffmpeg
import subprocess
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

def convert_vertical_to_horizontal(input_path, output_path, target_width=1920, target_height=1080):
    """縦長動画を横向きに変換して黒帯で補完（テレビ用）"""
    rotation = get_rotation_metadata(input_path)
    print(f"検出された回転角度: {rotation}°")

    # 回転処理が必要なら、フィルターを追加
    vf_filters = []
    if rotation == 90:
        vf_filters.append("transpose=1")
    elif rotation == 270:
        vf_filters.append("transpose=2")
    elif rotation == 180:
        vf_filters.append("transpose=1,transpose=1")

    # スマホ動画は通常縦長なので、黒帯で16:9にする
    # 縦を高さに合わせてスケーリングし、横をパディング
    vf_filters.append(f"scale=-1:{target_height}")
    vf_filters.append(f"pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2:black")

    full_filter = ",".join(vf_filters)

    (
        ffmpeg
        .input(input_path)
        .output(
            output_path,
            vf=full_filter,
            vcodec='libx264',
            acodec='aac',
            strict='experimental',
            metadata='rotate=0'
        )
        .overwrite_output()
        .run()
    )

    print(f"横長に変換された動画を保存しました: {output_path}")


_data_dir = Path(__file__).parent.parent.parent / "data" / "video"
input_file = str(_data_dir / "IMG_0879.MP4")
output_file = str(_data_dir / "IMG_0879_2.MP4")

convert_vertical_to_horizontal(input_file, output_file)
