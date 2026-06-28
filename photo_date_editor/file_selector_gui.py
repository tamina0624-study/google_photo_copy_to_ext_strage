import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'google_photos', 'lib'))

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from pillow_heif import HeifFile
from pathlib import Path
import cv2
import photo_properties
from tkinter import messagebox
import global_params
import re


def get_thumbnail(file_path, size=(200, 200)):
    ext = os.path.splitext(file_path)[1].lower()
    if ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
        try:
            img = Image.open(file_path)
            img.thumbnail(size)
            return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Error loading image {file_path}: {e}")
    elif ext in ['.mp4', '.avi', '.mov', '.mkv']:
        try:
            cap = cv2.VideoCapture(file_path)
            success, frame = cap.read()
            cap.release()
            if success:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                img.thumbnail(size)
                return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Error loading video {file_path}: {e}")
    elif ext in ['.heic']:
        try:
            heif_file = HeifFile(file_path)
            thumb = heif_file.to_pillow()
            thumb.thumbnail((200, 200))
            return ImageTk.PhotoImage(thumb)
        except Exception as e:
            print(f"Error loading video {file_path}: {e}")
            
            
    return None

def bind_double_click(widget, file_path):
    widget.bind("<Double-Button-1>", lambda e: on_select(file_path))

def on_select(file_path):
    selected_file['path'] = file_path
    root.destroy()

selected_file = {'path': None}
global root
global entry
global label_img1
global label_img3
global frame1
global label_text1_2
global label_text1_3
global label_text3_2
global label_text3_3
global parent_foldername

def show_file_selector_gui(file_list):
    global root
    global_params.inputtedPhotoDateTime = ""
    selected_file = {'path': None}
    root = tk.Tk()
    root.title("ファイルセレクター")
    root.geometry("1000x600")

    # 外枠フレーム
    container = ttk.Frame(root)
    container.pack(fill="both", expand=True)

    # キャンバス（スクロール対象）
    canvas = tk.Canvas(container)
    canvas.pack(side="left", fill="both", expand=True)

    # スクロールバー（縦・横）
    yscrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    yscrollbar.pack(side="right", fill="y")

    xscrollbar = ttk.Scrollbar(root, orient="horizontal", command=canvas.xview)
    xscrollbar.pack(side="bottom", fill="x")

    # スクロール設定
    canvas.configure(yscrollcommand=yscrollbar.set, xscrollcommand=xscrollbar.set)

    # 中身のフレーム
    scroll_frame = ttk.Frame(canvas)
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

    # サイズ変化時にスクロールエリアを更新
    def on_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    scroll_frame.bind("<Configure>", on_configure)

    # --- サムネイル表示1 ---
    global label_img1
    global frame1
    global label_text1_2
    global label_text1_3

    file_path1=""
    thumb1 = get_thumbnail(file_path1)
    frame1 = ttk.Frame(scroll_frame, padding=5)
    frame1.grid(row=0, column=0, padx=10, pady=10)

    label_img1 = tk.Label(frame1, image=thumb1)
    label_img1.image = thumb1
    label_img1.pack()

    label_text1 = tk.Label(frame1, text=file_path1, wraplength=150)
    label_text1.pack()

    win_def_props1 = photo_properties.get_basic_file_properties(file_path1)
    win_props1 = photo_properties.get_windows_extended_properties(file_path1)

    if '作成日時' in win_props1.keys():
      text_tmp="作成日時"+win_props1["作成日時"]
    else:
      text_tmp="作成日時 unknown"

    label_text1_2 = tk.Label(frame1, text=text_tmp, wraplength=150)
    label_text1_2.pack()

    if '撮影日時' in win_props1.keys():
      text_tmp="撮影日時"+win_props1["撮影日時"]
    else:
      text_tmp="撮影日時 unknown"

    label_text1_3 = tk.Label(frame1, text=text_tmp, wraplength=150)
    label_text1_3.pack()

    global entry1
    entry1 = tk.Entry(frame1, width=40)
    entry1.pack(padx=10, pady=10)
    
    button1 = tk.Button(frame1, text="決定", command=on_button_click1)
    button1.pack(padx=10, pady=10)

    # --- サムネイル表示2 ---
    global parent_foldername
    file_path2=file_list[0]
    parent_foldername_tmp = Path(file_path2)
    parent_foldername=parent_foldername_tmp.parent.name
    
    filename=parent_foldername_tmp.stem
    speculated_photodate=Get_screenshot_photoDate(filename)

    thumb2 = get_thumbnail(file_path2)
    frame2 = ttk.Frame(scroll_frame, padding=5)
    frame2.grid(row=0, column=1, padx=10, pady=10)

    label_img2 = tk.Label(frame2, image=thumb2)
    label_img2.image = thumb2
    label_img2.pack()

    label_text2_1 = tk.Label(frame2, text=file_path2, wraplength=150)
    label_text2_1.pack()

    win_def_props1 = photo_properties.get_basic_file_properties(file_path2)
    win_props1 = photo_properties.get_windows_extended_properties(file_path2)

    if '作成日時' in win_props1.keys():
      text_tmp="作成日時"+win_props1["作成日時"]
    else:
      text_tmp="作成日時 unknown"

    label_text2_2 = tk.Label(frame2, text=text_tmp, wraplength=150)
    label_text2_2.pack()

    if '撮影日時' in win_props1.keys():
      text_tmp="撮影日時"+win_props1["撮影日時"]
    else:
      text_tmp="撮影日時 unknown"

    label_text2_3 = tk.Label(frame2, text=text_tmp, wraplength=150)
    label_text2_3.pack()

    # --- サムネイル表示3 ---
    global label_img3
    global label_text3_2
    global label_text3_3
    file_path3=""
    thumb3 = get_thumbnail(file_path3)
    frame3 = ttk.Frame(scroll_frame, padding=5)
    frame3.grid(row=0, column=2, padx=10, pady=10)

    label_img3 = tk.Label(frame3, image=thumb3)
    label_img3.image = thumb3
    label_img3.pack()

    label_text3_1 = tk.Label(frame3, text=file_path3, wraplength=150)
    label_text3_1.pack()

    win_def_props1 = photo_properties.get_basic_file_properties(file_path3)
    win_props1 = photo_properties.get_windows_extended_properties(file_path3)

    if '作成日時' in win_props1.keys():
      text_tmp="作成日時"+win_props1["作成日時"]
    else:
      text_tmp="作成日時 unknown"

    label_text3_2 = tk.Label(frame3, text=text_tmp, wraplength=150)
    label_text3_2.pack()

    if '撮影日時' in win_props1.keys():
      text_tmp="撮影日時"+win_props1["撮影日時"]
    else:
      text_tmp="撮影日時 unknown"

    label_text3_3 = tk.Label(frame3, text=text_tmp, wraplength=150)
    label_text3_3.pack()

    global entry3
    entry3 = tk.Entry(frame3, width=40)
    entry3.pack(padx=10, pady=10)
    
    button3 = tk.Button(frame3, text="決定", command=on_button_click3)
    button3.pack(padx=10, pady=10)



    frame4 = ttk.Frame(scroll_frame, padding=5)
    frame4.grid(row=1, column=1, padx=10, pady=10)
    global entry
    print(speculated_photodate)
    entry = tk.Entry(frame4, width=40,text=speculated_photodate)
    entry.pack(padx=10, pady=10)
    entry.insert(0, speculated_photodate)
    
    if speculated_photodate != "":
      global_params.inputtedPhotoDateTime = speculated_photodate
      root.destroy()
      return
    
    button = tk.Button(frame4, text="決定", command=on_button_click)
    button.pack(padx=10, pady=10)


    root.mainloop()
    return selected_file['path']


def on_button_click():
    global_params.inputtedPhotoDateTime = entry.get()
    root.destroy()


def on_button_click1():
    global label_img1
    global frame1
    global label_text1_2
    global label_text1_3
    global parent_foldername

    filename_tmp = entry1.get()
    filepath=global_params.output_folder+r"/"+r"/"+filename_tmp

    file_path = Path(filepath)
    filepath = str(file_path)
    print(filepath)

    if file_path.exists() == False:
       print("ファイルが存在しません")
       return

    thumb = get_thumbnail(filepath)
    label_img1.config(image=thumb)
    label_img1.image = thumb
    label_img1.pack()
    
    win_def_props1 = photo_properties.get_basic_file_properties(filepath)
    win_props1 = photo_properties.get_windows_extended_properties(filepath)

    if '作成日時' in win_props1.keys():
      text_tmp="作成日時"+win_props1["作成日時"]
    else:
      text_tmp="作成日時 unknown"

    label_text1_2.config(text=text_tmp)

    if '撮影日時' in win_props1.keys():
      text_tmp="撮影日時"+win_props1["撮影日時"]
    else:
      text_tmp="撮影日時 unknown"

    label_text1_3.config(text=text_tmp)


def on_button_click3():
    global label_img3
    global label_text3_2
    global label_text3_3
    global parent_foldername

    filename_tmp = entry3.get()
    filepath=global_params.output_folder+r"/"+r"/"+filename_tmp
    
    file_path = Path(filepath)
    filepath = str(file_path)
    print(filepath)

    if file_path.exists() == False:
       print("ファイルが存在しません")
       return

    thumb = get_thumbnail(filepath)
    label_img3.config(image=thumb)
    label_img3.image = thumb

    win_def_props1 = photo_properties.get_basic_file_properties(filepath)
    win_props1 = photo_properties.get_windows_extended_properties(filepath)

    if '作成日時' in win_props1.keys():
      text_tmp="作成日時"+win_props1["作成日時"]
    else:
      text_tmp="作成日時 unknown"

    label_text3_2.config(text=text_tmp)

    if '撮影日時' in win_props1.keys():
      text_tmp="撮影日時"+win_props1["撮影日時"]
    else:
      text_tmp="撮影日時 unknown"

    label_text3_3.config(text=text_tmp)


def Get_screenshot_photoDate(filename):
  result=""
  print(filename)
  if filename.startswith("Screenshot_"):
    # 正規表現で日付と時間部分を取り出す
    match = re.search(r"(\d{4})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{2})", filename)
    print(match)
    if match:
        year, month, day, hour, minute, second = match.groups()
        # フォーマットを整える
        formatted_time = f"{year}/{month}/{day} {hour}:{minute}:{second}"
        result=formatted_time
  print(result)
  return result

# --- 使用例 ---
if __name__ == "__main__":
    files = [
        "path/to/image1.jpg",
        "path/to/video1.mp4",
        "path/to/image2.png",
        "path/to/video2.mov"
    ]
    selected = show_file_selector_gui(files)
    if selected:
        print("選択されたファイル:", selected)
