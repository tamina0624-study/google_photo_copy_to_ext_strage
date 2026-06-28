# Google Photos 整理ツール

Google Photos から Takeout でエクスポートした ZIP ファイルを、撮影日ごとのフォルダに自動整理する Python ツール群です。

---

## フォルダ構成

```
python/
├── requirements.txt
│
├── google_photos/
│   ├── lib/               共通ライブラリ（他スクリプトが参照）
│   │   ├── photo_properties.py
│   │   └── global_params.py
│   │
│   ├── pipeline/          メインフロー（① → ② → ③ の順で実行）
│   │   ├── download.py        ① ZIP ダウンロード
│   │   ├── extract_zip.py     ② ZIP 解凍
│   │   ├── organize_photos.py ③ 写真・動画の日時整理・移動
│   │   └── organize_gifs.py   ③ GIF の日時整理・移動
│   │
│   ├── utils/             補助ユーティリティ（個別に使用）
│   │   ├── file_rename.py
│   │   ├── fix_folder_encoding.py
│   │   └── rename_edited.py
│   │
│   ├── video/             動画専用ツール
│   │   ├── convert_to_landscape.py
│   │   └── rotate_video.py
│   │
│   ├── download_list.txt  ダウンロードする ZIP の URL 一覧
│   └── file_list.txt      リネーム対象ファイル一覧
│
└── photo_date_editor/     日時手動登録 GUI ツール
    ├── file_selector_gui.py
    └── organize_unknown.py
```

---

## Google Photos アーカイブの仕様

### アーカイブの構成

Google Photos の Takeout エクスポートは、複数の ZIP ファイルに分割されて提供されます。

各 ZIP を解凍すると、写真・動画ファイルと JSON メタデータファイルが含まれています。

```
takeout-20250405T085320Z-001.zip
  └── Takeout/Google フォト/
        ├── IMG_1234.jpg
        ├── IMG_1234.jpg.json          ← 対応するメタデータ
        ├── IMG_5678.jpg
        └── IMG_5678.jpg.supplemental-metadata.json
```

### JSON メタデータの内容

各写真ファイルと同名（拡張子に `.json` を追加したもの）の JSON ファイルに、撮影日時などが記録されています。

```json
{
  "title": "IMG_1234.jpg",
  "photoTakenTime": {
    "timestamp": "1617609600",
    "formatted": "Apr 5, 2021, 9:00:00 AM UTC"
  }
}
```

`photoTakenTime.formatted` の値は **UTC** で記録されており、このツールが JST（+9時間）に変換して使用します。

### ZIP をまたぐメタデータ問題

**写真ファイルとその JSON メタデータが、異なる ZIP に格納されている場合があります。**

```
takeout-001.zip  →  IMG_1234.jpg          （写真）
takeout-002.zip  →  IMG_1234.jpg.json     （メタデータ）← 別ZIPに入っている
```

この問題への対策として、`extract_zip.py` で**全 ZIP を先にまとめて解凍**してから `organize_photos.py` を実行することが重要です。ZIP を 1 つずつ解凍・整理する方式では、メタデータが未展開のまま写真を処理してしまい、日時が `unknown` と判定されます。

```
【正しい順序】
① 全ZIPをダウンロード
② extract_zip.py で全ZIP を一括解凍  ← 全メタデータが揃った状態にする
③ organize_photos.py で日時整理
```

### 日時の解決ロジック（`organize_photos.py`）

| 優先度 | 取得元 | 備考 |
|---|---|---|
| 1 | Windows 拡張プロパティ「撮影日時」 | 写真ファイルに既に記録済みの場合 |
| 2 | Windows 拡張プロパティ「メディアの作成日時」 | 動画ファイルの場合 |
| 3 | 同フォルダ内の `.json` メタデータ | UTC → JST 変換して使用 |
| — | 上記すべて失敗 | `unknown/` フォルダに移動し、GUI で手動登録 |

---

## 環境構築

**動作要件**

- Windows 10 / 11
- Python 3.10 以上

**インストール**

```bash
pip install -r requirements.txt
```

---

## 使い方

### メインフロー

#### ① `pipeline/download.py` — ZIP ダウンロード

Google Photos Takeout の ZIP を Edge ブラウザ経由でダウンロードし、作業フォルダに移動します。

1. `google_photos/download_list.txt` にダウンロード URL を 1 行 1 URL で記載
2. スクリプト内の `config_file`（URL一覧のパス）と `destination_dir`（保存先）を変更
3. 実行

```bash
python google_photos/pipeline/download.py
```

#### ② `pipeline/extract_zip.py` — ZIP 解凍

ダウンロードフォルダ内の ZIP をすべて解凍します。

スクリプト内の `zip_folder` と `photo_folder` を変更して実行します。

```bash
python google_photos/pipeline/extract_zip.py
```

#### ③ `pipeline/organize_photos.py` — 写真・動画の日時整理

解凍したファイルの撮影日時を取得し、`202504__` 形式のフォルダに振り分けます。日時の解決ロジックは「[Google Photos アーカイブの仕様](#google-photos-アーカイブの仕様)」を参照してください。

対象：GIF・JSON・INI 以外の全ファイル

```bash
python google_photos/pipeline/organize_photos.py
```

#### `pipeline/organize_gifs.py` — GIF の日時整理

`organize_photos.py` の GIF ファイル専用版です。

```bash
python google_photos/pipeline/organize_gifs.py
```

---

### 日時手動登録 GUI（`photo_date_editor/`）

`organize_photos.py` で日時を自動判定できず `unknown/` に移動されたファイルを、GUI で確認しながら手動で日時を登録して振り分けます。

1. スクリプト内の `photo_folder`（= unknownフォルダ）と `output_folder` を設定
2. 実行するとファイルごとにサムネイル付きのウィンドウが表示される
3. 日時を `YYYY/MM/DD HH:MM:SS` 形式で入力して「決定」をクリック

```bash
python photo_date_editor/organize_unknown.py
```

---

### 補助ユーティリティ（`utils/`）

個別の状況に応じて単体で実行するツールです。

#### `utils/file_rename.py` — ファイル一括リネーム

`google_photos/file_list.txt` に記載したファイル名に基づいてリネームします。

```bash
python google_photos/utils/file_rename.py
```

#### `utils/fix_folder_encoding.py` — フォルダ名の文字化け修正

フォルダ名に混入した不可視 Unicode 文字（右書き制御文字など）を除去・正規化します。整理後のフォルダ名がおかしいときに使います。

```bash
python google_photos/utils/fix_folder_encoding.py
```

#### `utils/rename_edited.py` — 「編集済み」を「edit」に一括置換

ファイル名の「編集済み」という文字列を「edit」に置換します。

```bash
python google_photos/utils/rename_edited.py
```

---

### 動画ツール（`video/`）

#### `video/convert_to_landscape.py` — 縦動画を横向きに変換

スマホで撮影した縦向き動画をテレビ向けの横向き（16:9、黒帯付き）に変換します。

スクリプト末尾の `input_file` / `output_file` を変更して実行します。

```bash
python google_photos/video/convert_to_landscape.py
```

#### `video/rotate_video.py` — 動画の向きを修正

回転メタデータが残っている動画を正しい向きで再エンコードします。

```bash
python google_photos/video/rotate_video.py
```

---

## 主な依存ライブラリ

| ライブラリ | 用途 |
|---|---|
| `pywin32` | Windows ファイルプロパティの読み書き・撮影日時の変更 |
| `pytz` | UTC → JST タイムゾーン変換 |
| `pillow` / `pillow-heif` | 画像サムネイル生成・HEIC 対応 |
| `opencv-python` | 動画サムネイル取得 |
| `ffmpeg-python` | 動画変換・回転 |
| `playsound` | 処理完了時の通知音 |
| `requests` | HTTP ダウンロード |
