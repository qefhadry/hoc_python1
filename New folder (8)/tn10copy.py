import tkinter as tk
import os, sys
from PIL import Image, ImageTk
from tkinterdnd2 import TkinterDnD, DND_FILES
import random
import math 

root = TkinterDnD.Tk()
root.overrideredirect(True)
root.config(bg='black')
root.wm_attributes("-transparentcolor", "black")
root.wm_attributes("-topmost", True)

# Màn hình
screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()

# Load ảnh
def get_path(filename):
    if getattr(sys, 'frozen', False):  # Nếu đang chạy trong exe
        base_path = sys._MEIPASS
    else:  # Nếu chạy script .py
        base_path = os.path.abspath(".")
    return os.path.join(base_path, filename)

# Load ảnh (target_size là kích thước mong muốn)
target_size = (200, 200)
img1 = Image.open(get_path("mahiru_bth.png")).resize(target_size, Image.LANCZOS)
img2 = Image.open(get_path("mahiru_k.png")).resize(target_size, Image.LANCZOS)
img3 = Image.open(get_path("mahiru_bth_right.png")).resize(target_size, Image.LANCZOS)
img4 = Image.open(get_path("tim.png")).resize((64, 64))

heart_img = ImageTk.PhotoImage(img4)
tk_img1 = ImageTk.PhotoImage(img1)
tk_img2 = ImageTk.PhotoImage(img2)
tk_img3 = ImageTk.PhotoImage(img3)

label = tk.Label(root, image=tk_img1, bg="black")
label.pack()

# Vị trí ban đầu (ở dưới cùng)
root.geometry(f"+100+{screen_h - target_size[1]}")

# ==================== CÁC HÀM ====================

def start_move(event):
    """Khi bắt đầu kéo"""
    global is_dr, time, dc
    time = 0
    is_dr = False
    dc = False   # ❌ dừng auto move khi kéo
    root.x = event.x
    root.y = event.y
    label.config(image=tk_img2)

def do_move(event):
    """Khi đang kéo"""
    global time
    time = 0
    x = root.winfo_x() + event.x - root.x
    y = root.winfo_y() + event.y - root.y
    root.geometry(f"+{x}+{y}")

def stop_move(event):
    """Khi thả chuột"""
    global v, time, is_dr, dc
    time = 0
    v = 0
    is_dr = True
    dc = True   # ✅ bật lại auto move
    label.config(image=tk_img1)
    drop_down()

def drop_down():
    """Hiệu ứng rơi"""
    global v, is_dr, time
    time = 0
    if not is_dr:
        return
    x = root.winfo_x()
    y = root.winfo_y()
    target_y = screen_h - (target_size[1] + 10)

    if y < target_y:
        y += v
        v += 1
        root.geometry(f"+{x}+{y}")
        root.after(10, drop_down)
    elif y > target_y:
        bounce_down()

def bounce_down():
    """Nảy khi chạm đất"""
    global v, is_dr, time
    time = 0
    if not is_dr:
        return
    x = root.winfo_x()
    y = root.winfo_y()
    target_y = screen_h - (target_size[1] + 10)

    y += v
    v += 1

    if y >= target_y:
        y = target_y
        v = -v // 2
        if abs(v) < 4:
            v = 0
            is_dr = False
            root.geometry(f"+{x}+{y}")
            return

    root.geometry(f"+{x}+{y}")
    root.after(10, bounce_down)

def time_check():
    """Đếm thời gian idle"""
    global time
    time += 100
    if time >= 2500:  
        time = 0
        di_chuyen()
    root.after(100, time_check)

def di_chuyen():
    """Chọn điểm đích mới"""
    global dc
    if not dc:
        return
    x = root.winfo_x()
    r = random.randint(50, screen_w - 200)  # random vị trí trong màn hình
    if abs(r - x) < 50:
        return  # bỏ qua nếu gần quá
    bd_di_chuyen(r)

def bd_di_chuyen(r):
    """Di chuyển tới điểm r"""
    global time
    if not dc:
        return
    x = root.winfo_x()
    y = root.winfo_y()

    if r > x:
        v1 = 3
        label.config(image=tk_img3)
    else:
        v1 = -3
        label.config(image=tk_img1)

    if abs(x - r) > 10:
        x += v1
        root.geometry(f"+{x}+{y}")
        root.after(10, lambda: bd_di_chuyen(r))
        time = 0
    else:
        root.geometry(f"+{r}+{y}")  # tới đích

def spawn_heart(heart_img,root, start_x, start_y, size, A, omega, v):
    """Tạo trái tim bay lên theo đường sóng sin trong 2 giây rồi biến mất"""
    heart_win = tk.Toplevel(root)
    heart_win.overrideredirect(True)
    heart_win.attributes("-topmost", True)
    heart_win.config(bg="black")
    heart_win.wm_attributes("-transparentcolor", "black")
    lbl = tk.Label(heart_win, image=heart_img, bg="black", bd=0)
    lbl.image = heart_img
    lbl.pack()

    # Đặt vị trí ban đầu
    heart_win.geometry(f"{size}x{size}+{start_x}+{start_y}")

    # Animate bay theo sóng
    def animate(t=0):
        if t < 25:  # 40 frame * 50ms = 2000ms
            # Công thức x,y
            x = start_x + int(A * math.sin(omega * t))
            y = start_y - v * t
            heart_win.geometry(f"{size}x{size}+{x}+{y}")
            heart_win.after(50, lambda: animate(t+1))
        else:
            heart_win.destroy()

    animate()
def on_drop(event):
    global time,heart_img
    x = root.winfo_x() + 80
    y = root.winfo_y()
    spawn_heart(heart_img,root, x+20, y,64,random.randint(20,40),(random.randint(2,4))/10,random.randint(9,11))
    spawn_heart(heart_img,root, x, y+15,64,random.randint(20,40),(random.randint(2,4))/10,random.randint(9,11))
    spawn_heart(heart_img,root, x-30, y,64,random.randint(20,40),(random.randint(2,4))/10,random.randint(9,11))
    time = 0



# ==================== BIẾN TOÀN CỤC ====================
time = 0
dc = True
is_dr = False
v = 0

time_check()

# ==================== BIND SỰ KIỆN ====================
label.bind("<Button-1>", start_move)
label.bind("<B1-Motion>", do_move)
label.bind("<ButtonRelease-1>", stop_move)
root.bind("<Escape>", lambda e: root.destroy())
label.drop_target_register(DND_FILES)
label.dnd_bind("<<Drop>>", on_drop)


root.mainloop()

"""
pyinstaller --onefile --noconsole --add-data "mahiru_bth.png;." --add-data "mahiru_k.png;." --add-data "mahiru_bth_right.png;." --add-data "tim.png;." tn10.py

"""
