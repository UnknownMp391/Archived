import os
import tkinter as tnr
from tkinter import messagebox as tnrmsg
import time
import platform
class Action:
    def __init__(self,name,images,fps,offset):
        self.name=name
        self.images=images
        self.fps=fps
        self.offset=offset
class DPP:
    def read_profile(self,profile):
        data={}
        current=None
        region=""
        for raw_line in profile.split("\n"):
            line=rawline.strip()
            if line.startswith("#"):
                continue
            elif line.startswith("[]"):
                region=line[1:-1]
                if region not in data:
                    data[region]=[]
                current={}
                data[region].append(current)
                continue
            else:
                raw_cmd,raw_arg=line.split("=",1)
                cmd=raw_cmd.strip()
                arg=raw_arg.strip()
                current[cmd]=arg
        #Merge config
        self.config={
            "SwitchTime",[10,20],
        }
        for region in data["General"]:
            for key,value in region:
                self.config[key]=value
        for region in data["Actions"]:
            for key,value in region:
                self.config["Action"+key]=value
        #Merge Action
        self.actions=[]
        for region in data["Action"]:
            action=Action(region["Name"],
                          region["Images"].split(","),
                          float(region["FPS"]),
                          float(region["Offset"]),
                          )
            self.actions[action.name]=action
    def get_display_info_linux(self):
        import subprocess
        import re
        displays = []
        output = subprocess.check_output(['xrandr']).decode('utf-8')
        lines = output.splitlines()
        for line in lines:
            match = re.match(r'^([A-Za-z0-9\-]+) connected ([0-9]+)x([0-9]+)\+([0-9]+)\+([0-9]+)', line)
            if match:
                width = int(match.group(2))
                height = int(match.group(3))
                left = int(match.group(4))
                top = int(match.group(5))
                displays.append({
                    'left': left,
                    'top': top,
                    'width': width,
                    'height': height
                })
        return displays
    def get_display_info_macos(self):
        displays = []
        for screen in NSScreen.screens():
            frame = screen.frame()
            displays.append({
                'left': frame.origin.x,
                'top': frame.origin.y,
                'width': frame.size.width,
                'height': frame.size.height
            })
        return displays
    def get_display_info_win(self):
        import win32api
        import win32con
        displays = []
        monitor_info = win32api.EnumDisplayMonitors(None, None)
        for monitor in monitor_info:
            monitor_info_ex = monitor[2]
            monitor_left = monitor_info_ex['Monitor'][0]
            monitor_top = monitor_info_ex['Monitor'][1]
            monitor_right = monitor_info_ex['Monitor'][2]
            monitor_bottom = monitor_info_ex['Monitor'][3]
            monitor_width = monitor_right - monitor_left
            monitor_height = monitor_bottom - monitor_top
            displays.append({
                'left': monitor_left,
                'top': monitor_top,
                'width': monitor_width,
                'height': monitor_height
            })
        return displays
    def get_display_info(self,system):
        match(system):
            case "Windows":
                return self.get_display_info_win()
            case "macOS":
                return self.get_display_info_macos()
            case "Linux":
                return self.get_display_info_linux()
            case _:
                return []
    def __init__(self):
        self.system=platform.system()
        self.displays=self.get_display_info(self.system)
        self.ok=False
        if displays:
            self.create_window()
        else:
            tnrmsg.showerror("Error","No OS Support!")
    def create_window(self):
        self.tk=tnr.Tk()
        self.tk.overrideredirect(True)
        screen_width = self.tk.winfo_screenwidth()
        screen_height = self.tk.winfo_screenheight()
        window_width = 300
        window_height = 200
        x_position = (screen_width - window_width) // 2
        y_position = (screen_height - window_height) // 2
        self.tk.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        self.label=tnr.Label(self.tk,text="Hello world")
        self.label.pack()
    def __call__(self):
        self.tk.mainloop()
dpp=DPP()
dpp()
