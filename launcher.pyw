"""
Master Spoofer Launcher
Ana başlatıcı dosya - kodlar lib/ klasöründe gizli
"""

import sys
import os

# PyInstaller ile paketlendiğinde geçici klasör kullan
if getattr(sys, 'frozen', False):
    # .exe olarak çalışıyor
    base_path = sys._MEIPASS
    lib_path = os.path.join(base_path, 'lib')
else:
    # Normal Python olarak çalışıyor
    base_path = os.path.dirname(__file__)
    lib_path = os.path.join(base_path, 'lib')

# lib klasörünü path'e ekle
if lib_path not in sys.path:
    sys.path.insert(0, lib_path)

# Ana GUI modülünü import et (modern versiyon)
try:
    from hwid_spoofer_gui_modern import main
except ImportError:
    # Fallback: eski GUI
    from hwid_spoofer_gui import main

if __name__ == "__main__":
    main()

