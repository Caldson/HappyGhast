import tkinter as tk
from tkinter import Menu
import ctypes
import os
import time
from PIL import Image, ImageTk
from pystray import MenuItem as traymenu
import pystray as tray
import threading
import time
from tkinter import messagebox
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    pass

ctypes.windll.user32.SetProcessDPIAware()
mutex_var = ctypes.windll.kernel32.CreateMutexW(None, False, "HappyGhastDesktopPetMutex")
if ctypes.windll.kernel32.GetLastError() == 183:
    messagebox.showerror("错误", "桌宠已运行")
    exit(0)

class HappyGhastPet:
    def __init__(self, root):
        self.root = root
        self.root.title("HappyGhast")
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "#000001")
        
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        
        self.SCALE = 8
        self.SIZE = 16 * self.SCALE
        
        self.x = self.screen_width - self.SIZE - 100
        self.y = self.screen_height - self.SIZE - 100
        
        self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y}")
        
        self.canvas = tk.Canvas(self.root, width=self.SIZE, height=self.SIZE, bg="#000001", highlightthickness=0)
        self.canvas.pack()
        
        self.ghast_image = None
        self.ghast = None
        
        self.load_image("smile")
        
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        
        self.canvas.bind("<ButtonPress-1>", self.on_drag_start)
        self.canvas.bind("<B1-Motion>", self.on_drag_motion)
        self.canvas.bind("<ButtonRelease-1>", self.on_drag_release)
        
        self.canvas.bind("<Button-3>", self.show_menu)
        
        self.menu = Menu(self.root, tearoff=0, bg="#333333", fg="white", activebackground="#555555")
        self.menu.add_command(label="喂食", command=self.feeding_food)
        self.menu.add_command(label="睡觉/唤醒", command=self.sleep_or_wake_up)
        self.menu.tools = Menu(self.menu, tearoff=0, bg="#333333", fg="white", activebackground="#555555")
        self.menu.tools.add_command(label="CMD", command=lambda: self.tools("CMD"))
        self.menu.tools.add_command(label="PowerShell", command=lambda: self.tools("PowerShell"))
        self.menu.tools.add_command(label="xagent（请确保已安装）", command=lambda: self.tools("xagent"))

        self.menu.add_separator()
        self.menu.add_cascade(label="小善魂的工具箱", menu=self.menu.tools)
        
        self.float_offset = 0
        self.float_direction = 1

        self.feeding_food_VAR = False
        self.hungry_set = False
        self.sleeping = False
        self.tools_using_var = False
        
        self.root.after(60000, self.hungry_percent_set)

        threading.Thread(target=self.tray, daemon=True).start()
        self.show_window()
        self.animate()
        
    def load_image(self, style="smile"):
        photo_path = os.path.join(os.path.dirname(__file__), "photo", f"{style}.png")
        try:
            original_image = Image.open(photo_path)
            scaled_image = original_image.resize((self.SIZE, self.SIZE), Image.NEAREST)
            self.ghast_image = ImageTk.PhotoImage(scaled_image)
            if self.ghast:
                self.canvas.itemconfig(self.ghast, image=self.ghast_image)
            else:
                self.ghast = self.canvas.create_image(self.SIZE//2, self.SIZE//2, image=self.ghast_image)
        except Exception as e:
            print(f"Error loading image: {e}")
               
    def on_drag_start(self, event):
        self.dragging = True
        self.drag_start_x = event.x
        self.drag_start_y = event.y
        
    def on_drag_motion(self, event):
        if self.dragging:
            delta_x = event.x - self.drag_start_x
            delta_y = event.y - self.drag_start_y
            self.x += delta_x
            self.y += delta_y
            
            self.x = max(0, min(self.x, self.screen_width - self.SIZE))
            self.y = max(0, min(self.y, self.screen_height - self.SIZE))
            
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y}")
            
    def on_drag_release(self, event):
        self.dragging = False
        
    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()
        
    def animate(self):
        if self.sleeping:
            float_y = int(self.float_offset * 8)
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y + float_y}")
            self.load_image("sleep")
        elif self.feeding_food_VAR:
            float_y = int(self.float_offset * 8)
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y + float_y}")
        elif self.dragging:
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y}")
            self.load_image("dragging")
        elif self.hungry_set:
            float_y = int(self.float_offset * 8)
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y + float_y}")
            self.load_image("hungry")
        elif self.tools_using_var:
            float_y = int(self.float_offset * 8)
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y + float_y}")
        else:
            self.float_offset += 0.15 * self.float_direction
            if abs(self.float_offset) > 1:
                self.float_direction *= -1
            float_y = int(self.float_offset * 8)
            self.root.geometry(f"{self.SIZE}x{self.SIZE}+{self.x}+{self.y + float_y}")
            self.load_image("smile")
        self.root.after(25, self.animate)
    def show_window(self):
        self.root.update()
        self.root.deiconify()
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.stop()
        threading.Thread(target=self.tray, daemon=True).start()
    def tray(self):
        self.tray_menu = [
            traymenu("显示桌宠", self.show_window),
            traymenu("隐藏桌宠", self.root.withdraw),
            traymenu("喂食", self.feeding_food),
            traymenu("睡觉/唤醒", self.sleep_or_wake_up),
            traymenu("退出", self.root.quit)
        ]
        icon_image = Image.open(f"{os.path.dirname(__file__)}\\photo\\smile.png")
        self.tray_icon = tray.Icon("HappyGhast", icon_image, "HappyGhast", self.tray_menu)
        self.tray_icon.run()
    def feeding_food(self):
        if self.feeding_food_VAR or self.sleeping:
            return
        self.feeding_food_VAR = True
        self.load_image("feeding_food1")
        self.root.after(1000, self.feeding_step2)
    
    def feeding_step2(self):
        self.load_image("feeding_food2")
        self.root.after(1000, self.feeding_step3)
    
    def feeding_step3(self):
        self.load_image("feeding_food3")
        self.root.after(1000, self.feeding_done)
    
    def feeding_done(self):
        self.feeding_food_VAR = False
        self.hungry_set = False
        self.load_image("smile")
        self.root.after(60000, self.hungry_percent_set)
    def hungry_percent_set(self):
        self.hungry_set = True
        self.load_image("hungry")
    def sleep_or_wake_up(self):
        if self.sleeping:
            # 唤醒
            self.wake_up()
        else:
            # 睡觉
            self.sleep()
    def sleep(self):
        if self.sleeping:
            return
        self.sleeping = True
        self.load_image("sleep")
    def wake_up(self):
        if not self.sleeping:
            return
        self.sleeping = False
        self.hungry_set = True
        self.load_image("hungry")
    def tools(self, tool_name):
        self.tools_using_var = True
        self.load_image("tools")
        self.root.after(1000, lambda: self.use_tool(tool_name))
    def use_tool(self, tool_name):
        if tool_name == "CMD":
            os.system("start cmd")
        elif tool_name == "PowerShell":
            os.system("start powershell")
        elif tool_name == "xagent":
            os.system("start xagent start")
        self.load_image("tick")
        self.root.after(1000, self.use_tool_end)
    def use_tool_end(self):
        self.tools_using_var = False
if __name__ == "__main__":
    root = tk.Tk()
    pet = HappyGhastPet(root)
    root.mainloop()