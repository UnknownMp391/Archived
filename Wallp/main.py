import pygame
import time
import os
import random
from win32gui import FindWindow, FindWindowEx, SendMessageTimeout, SendMessage
from ctypes import windll

def find_desktop_hwnd():
    hwnd = FindWindow("Progman", "Program Manager")
    SendMessageTimeout(hwnd, 0x052C, 0, None, 0, 0x03E8)
    hwnd_WorkW = None
    while True:
        hwnd_WorkW = FindWindowEx(None, hwnd_WorkW, "WorkerW", None)
        if not hwnd_WorkW:
            continue
        hView = FindWindowEx(hwnd_WorkW, None, "SHELLDLL_DefView", None)
        if not hView:
            continue
        h = FindWindowEx(None, hwnd_WorkW, "WorkerW", None)
        while h:
            SendMessage(h, 0x0010, 0, 0)  # WM_CLOSE
            h = FindWindowEx(None, hwnd_WorkW, "WorkerW", None)
        break
    return hwnd

def get_real_screen_size():
    """Returns the actual screen size considering DPI scaling."""
    user32 = windll.user32
    user32.SetProcessDPIAware()  # Enable DPI awareness for the process
    width = user32.GetSystemMetrics(0)
    height = user32.GetSystemMetrics(1)
    return width, height

class App:
    def __init__(self):
        self.loadcfg()
        self.bind_to_desktop()
        pygame.display.init()

        # Get actual screen size
        screen_width, screen_height = get_real_screen_size()
        self.swid = screen_width * self.screen_ratio
        self.shei = screen_height * self.screen_ratio
        self.ssize = (int(self.swid), int(self.shei))

        pygame.quit()
        pygame.init()
        self.screen = pygame.display.set_mode(self.ssize, pygame.NOFRAME)
        print(f"Screen size: {self.ssize}")

        self.pics = []
        self.cpics = []
        self.turn = False
        self.lturnt = 0
        self.caph = 0
        self.gapt = 0
        self.swt = self.swt / 256
        self.swtwt = self.swt * 0.9
        self.upttime = self.nutime
        self.addpics(self.imagepath)

    def bind_to_desktop(self):
        """Bind the Pygame window to the desktop."""
        hw = find_desktop_hwnd()
        os.environ['SDL_WINDOWID'] = str(hw)
        os.environ['SDL_VIDEODRIVER'] = 'windib'

    def check_desktop_binding(self):
        """Check if the desktop binding is lost and rebind if necessary."""
        current_hwnd = os.environ.get('SDL_WINDOWID', None)
        new_hwnd = str(find_desktop_hwnd())
        if current_hwnd != new_hwnd:
            print("Desktop binding lost. Rebinding...")
            self.bind_to_desktop()
            # Reapply the Pygame display to the new desktop binding
            pygame.display.quit()
            pygame.display.init()
            self.screen = pygame.display.set_mode(self.ssize, pygame.NOFRAME)
        
    def __call__(self, gap=10, swt=2.5):
        self.run = True
        self.cpics = self.pics[:]
        self.cpic = pygame.Surface((self.swid, self.shei))
        self.npic = pygame.Surface((self.swid, self.shei))
        self.frame = pygame.Surface((self.swid, self.shei))
        self.cpic.blit(self.screen, (0, 0))
        self.npic.blit(self.readpic(), (0, 0))
        self.lwaitt = time.time()
        self.npic.set_alpha(0)
        self.turn = True
        print("Start 0")
        while self.run:
            self.curtime = time.time()

            # Check and rebind if necessary
            self.check_desktop_binding()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.run = False

            if self.turn:
                if self.lturnt == 0:
                    self.lturnt = self.curtime
                    self.caph = 0
                    self.upttime = self.swtwt
                    self.npic.set_alpha(self.caph)
                    self.turns = self.curtime
                else:
                    lt = self.curtime - self.lturnt
                    if lt >= self.swt:
                        if self.caph < 256:
                            self.lturnt = self.curtime
                            self.caph += round(lt / self.swt)
                            self.npic.set_alpha(self.caph)
                        else:
                            self.cpic.blit(self.npic, (0, 0))
                            self.cpic.set_alpha(255)
                            self.npic.blit(self.readpic(), (0, 0))
                            self.npic.set_alpha(0)
                            self.turn = False
                            self.lturnt = 0
                            self.lwaitt = self.curtime
                            self.upttime = self.nutime
                            print("End", self.curtime - self.turns)
            self.frame.fill((0, 0, 0))
            self.frame.blit(self.cpic, (0, 0))
            self.frame.blit(self.npic, (0, 0))
            self.screen.blit(self.frame, (0, 0))
            pygame.display.update()
            time.sleep(self.upttime)
            if self.curtime - self.lwaitt >= self.gapt and not self.turn:
                print("Start", self.curtime - self.lwaitt)
                self.lwait = self.curtime
                self.turn = True
        pygame.quit()
    def loadcfg(self):
        config_path = os.path.join(os.path.dirname(__file__), "../config.ini")
        with open(config_path, 'r') as f:
            r = f.read()

        d = {"image.path": "%FILE%/images/", "time.gap": 60, "time.switch": 2.5, "time.update.idle": 1, "screen.ratio": 1}
        for l in r.split("\n"):
            try:
                print(l.strip())
                k, v = l.strip().split("=", 1)
                d[k] = v
            except:
                pass
        self.gapt = float(d["time.gap"])
        self.swt = float(d["time.switch"])
        self.nutime = float(d["time.update.idle"])
        self.screen_ratio = float(d["screen.ratio"])
        if d["image.path"].startswith("%FILE%"):
            d["image.path"] = os.path.join(os.path.dirname(__file__), "..", d["image.path"][7:])
        self.imagepath = d["image.path"]
    def readpic(self):
        r=random.choice(self.cpics)
        self.cpics.remove(r)
        if len(self.cpics)==0:self.cpics=self.pics[:]
        return self.loadpic(r)
    def loadpic(self, r):
        # Load the image
        raw = pygame.image.load(r)
        wid, hei = raw.get_rect().size
        # Calculate aspect ratios
        aspect_ratio_screen = self.swid / self.shei
        aspect_ratio_image = wid / hei
        # Determine the final scale to fill the screen
        if aspect_ratio_image > aspect_ratio_screen:
            # Image is wider than screen, fit by height and crop width
            new_hei = self.shei
            new_wid = round(self.shei * wid / hei)
        else:
            # Image is taller than screen, fit by width and crop height
            new_wid = self.swid
            new_hei = round(self.swid * hei / wid)
        # Scale the image
        res = pygame.transform.scale(raw, (new_wid, new_hei))
        # Prepare the output surface
        out = pygame.Surface(self.ssize)
        # Calculate positions to center the image on the screen and crop it
        x_offset = (new_wid - self.swid) // 2
        y_offset = (new_hei - self.shei) // 2
        # Blit the scaled image onto the output surface, cropping the excess parts
        out.blit(res, (-x_offset, -y_offset))
        return out

    def addpic(self,pth):self.pics.append(pth)
    def addpics(self,pth):
        for i in os.listdir(pth):
            if i.endswith(".png") or i.endswith(".jpg"):
                self.addpic(os.path.join(pth,i))
t=App()
t()
