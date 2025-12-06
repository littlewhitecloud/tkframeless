import platform
from ctypes import WINFUNCTYPE, c_uint64, windll
from tkinter import Button, Event, Frame, Tk, Toplevel
from typing import Optional

from .data import *


def configure_window(master: Tk | Toplevel) -> any:
    """Make window borderless"""
    master.iconbitmap("") # magic to get the hwnd, why?

    def WndProc(hwnd: any, msg: any, wp: any, lp: any) -> any:
        """Handle message"""
        if msg == WM_NCCALCSIZE and wp:
            lpncsp = NCCALCSIZE_PARAMS.from_address(lp)
            lpncsp.rgrc[0].top -= titlebarheight

        return windll.user32.CallWindowProcW(*map(c_uint64, (globals()[old], hwnd, msg, wp, lp)))

    titlebarheight = master.winfo_rooty() - master.winfo_y() - (1 if "11" == platform.win32_ver()[0] else 0)
    hwnd = windll.user32.GetParent(master.winfo_id())

    old, new = "old", "new"
    prototype = WINFUNCTYPE(c_uint64, c_uint64, c_uint64, c_uint64, c_uint64)

    globals()[old] = None
    globals()[new] = prototype(WndProc)
    globals()[old] = windll.user32.GetWindowLongPtrA(hwnd, GWL_WNDPROC)
    windll.user32.SetWindowLongPtrW(hwnd, GWL_WNDPROC, globals()[new])

    windll.user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, SWP_NOSIZE | SWP_NOMOVE | SWP_FRAMECHANGED)

    master.geometry(f"{master.winfo_width()}x{master.winfo_height()}") # in case of the user didn't call geometry to set size

    return hwnd


class TitlebarButton(Button):
    def __init__(self, master: any, **kwargs):
        super().__init__(master, kwargs)

        self.bg = kwargs.get("background") if kwargs.get("background") != None else "#f0f0f0"
        self.bg_hover = self._blend_colors(self.bg, "#e9e9e9", 0.5)
        self.bg_press = self._blend_colors(self.bg, "#f2f2f2", 0.5)

        self.config(activebackground=self.bg_press)
        self.bind("<Enter>", lambda _: self.config(background=self.bg_hover))
        self.bind("<Leave>", lambda _: self.config(background=self.bg))

    def _blend_colors(self, base, overlay, alpha):
        base_rgb = self._hex_to_rgb(base)
        overlay_rgb = self._hex_to_rgb(overlay)

        return self._rgb_to_hex(
            (
                base_rgb[0] * (1 - alpha) + overlay_rgb[0] * alpha,
                base_rgb[1] * (1 - alpha) + overlay_rgb[1] * alpha,
                base_rgb[2] * (1 - alpha) + overlay_rgb[2] * alpha,
            )
        )

    def _hex_to_rgb(self, hex_color):
        return tuple(int(hex_color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))

    def _rgb_to_hex(self, rgb) -> str:
        return "#{:02x}{:02x}{:02x}".format(
            max(0, min(255, int(rgb[0]))), max(0, min(255, int(rgb[1]))), max(0, min(255, int(rgb[2])))
        )


class Titlebar(Frame):
    def __init__(self, master: Tk | Toplevel):
        super().__init__(master)

        # config window
        self.hwnd = configure_window(master)
        self.fullscreen = False

        # create widgets
        self.minimize = TitlebarButton(self, text="\u2014", font=("", 8))
        self.maximize = TitlebarButton(self, text="\ue922", font=("Segoe Fluent Icons", 8))
        self.close = TitlebarButton(self, text="\ue8bb", font=("Segoe Fluent Icons", 8))
        self.close.bg_hover = "#e81123"

        # config
        for _ in (self.close, self.maximize, self.minimize):
            _.config(foreground="black", relief="flat")
            _.config(bd=0, width=8, height=20, relief="flat")
            _.pack(fill="x", side="right")

        self.config(height=30)
        self.close.config(command=master.quit)
        self.minimize.config(command=master.iconify)
        self.maximize.config(command=self.window_maximize)

        # bind
        self.bind("<B1-Motion>", self.window_moving)
        self.bind("<Double-Button-1>", self.window_maximize)

        # pack
        self.pack(fill="x", expand=False, side="top")
        self.pack_propagate(False)

    def window_restore(self) -> None:
        """Restore window"""
        self.fullscreen = not self.fullscreen

        windll.user32.ShowWindow(self.hwnd, SW_NORMAL)

    def window_maximize(self, _: Optional[Event] = None) -> None:
        """Fullscreen window"""
        if self.fullscreen:
            self.window_restore()
            return
        self.fullscreen = not self.fullscreen  # trick

        windll.user32.ShowWindow(self.hwnd, SW_MAXIMIZE)

    def window_moving(self, _: Event) -> None:
        """Move window"""
        windll.user32.ReleaseCapture()
        windll.user32.SendMessageA(self.hwnd, WM_SYSCOMMAND, SC_MOVE + HTCAPTION, 0)