__version__ = "1.0.0.0"
__author__ = "littlewhitecloud"

from sys import platform

if platform != "win32":
    raise OSError("Use win32 platform to import this package")
del platform

from .frameless import configure_window, Titlebar, TitlebarButton