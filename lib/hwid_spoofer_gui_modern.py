"""
HWID Spoofer - Professional Minimal UI
Siyah-beyaz, profesyonel, minimal tasarım
"""

import os
import sys
import ctypes
import threading
import tkinter as tk
from tkinter import messagebox, Canvas, Frame, Text, Scrollbar
from tkinter import ttk
from hardware_spoofer import HardwareSpoofer

try:
    from PIL import Image, ImageDraw, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

class ProfessionalHWIDSpooferUI:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.setup_colors()
        
        # Hardware Spoofer
        try:
            self.spoofer = HardwareSpoofer(log_callback=self.on_log)
        except PermissionError:
            messagebox.showerror("Yetki Hatası", 
                               "Bu uygulama yönetici yetkileri gerektirir!")
            self.root.destroy()
            return
        
        self.create_ui()
    
    def setup_window(self):
        """Pencere ayarları"""
        self.root.title("HWID Spoofer Pro")
        self.root.geometry("900x650")
        self.root.resizable(False, False)
        self.root.configure(bg='#0a0a0a')
    
    def setup_colors(self):
        """Renk paleti - Profesyonel siyah-beyaz"""
        self.colors = {
            'bg': '#0a0a0a',           # Çok koyu siyah
            'card': '#141414',          # Koyu gri (kartlar)
            'card_hover': '#1a1a1a',    # Hover rengi
            'border': '#2a2a2a',        # Border
            'text_white': '#ffffff',    # Beyaz
            'text_gray': '#8a8a8a',     # Gri
            'text_dark_gray': '#4a4a4a',# Koyu gri
            'accent': '#ffffff',        # Vurgu (beyaz)
            'success': '#ffffff',       # Başarı (beyaz)
            'error': '#666666',         # Hata (gri)
        }
        
        # Scrollbar stilini ayarla
        self.setup_scrollbar_style()
    
    def setup_scrollbar_style(self):
        """Scrollbar stilini özelleştir"""
        style = ttk.Style()
        style.theme_use('default')
        
        # Vertical scrollbar
        style.configure(
            'Dark.Vertical.TScrollbar',
            background=self.colors['card'],
            troughcolor=self.colors['card'],
            bordercolor=self.colors['card'],
            arrowcolor=self.colors['text_gray'],
            darkcolor=self.colors['card'],
            lightcolor=self.colors['card']
        )
        
        style.map(
            'Dark.Vertical.TScrollbar',
            background=[
                ('active', self.colors['border']),
                ('!active', self.colors['card'])
            ]
        )
    
    def create_ui(self):
        """Ana UI oluştur"""
        # Ana container
        main_container = Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Başlık
        self.create_header(main_container)
        
        # İçerik alanı (2 sütun: sol = butonlar, sağ = log)
        content_frame = Frame(main_container, bg=self.colors['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # Sol sütun - Butonlar
        left_panel = Frame(content_frame, bg=self.colors['bg'])
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 15))
        
        self.create_action_buttons(left_panel)
        
        # Sağ sütun - Log
        right_panel = Frame(content_frame, bg=self.colors['bg'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_log_panel(right_panel)
        
        # Footer
        self.create_footer(main_container)
    
    def create_header(self, parent):
        """Başlık alanı"""
        header_frame = Frame(parent, bg=self.colors['bg'])
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Ana başlık
        title_label = tk.Label(
            header_frame,
            text="HWID SPOOFER",
            font=('Segoe UI', 28, 'bold'),
            fg=self.colors['text_white'],
            bg=self.colors['bg']
        )
        title_label.pack(anchor='w')
        
        # Alt başlık
        subtitle_label = tk.Label(
            header_frame,
            text="Professional Hardware ID Modification Tool",
            font=('Segoe UI', 10),
            fg=self.colors['text_gray'],
            bg=self.colors['bg']
        )
        subtitle_label.pack(anchor='w', pady=(5, 0))
        
        # Ayırıcı çizgi
        separator = Frame(header_frame, bg=self.colors['border'], height=1)
        separator.pack(fill=tk.X, pady=(15, 0))
    
    def create_action_buttons(self, parent):
        """Aksiyon butonları"""
        # Başlık
        tk.Label(
            parent,
            text="OPERATIONS",
            font=('Segoe UI', 11, 'bold'),
            fg=self.colors['text_gray'],
            bg=self.colors['bg']
        ).pack(anchor='w', pady=(0, 15))
        
        # Butonlar
        buttons = [
            {
                'title': 'PERMANENT SPOOF',
                'desc': 'Registry değişiklikleri kalıcı',
                'command': self.permanent_spoof
            },
            {
                'title': 'TEMPORARY SPOOF',
                'desc': 'System Restore ile geri alınabilir',
                'command': self.temporary_spoof
            },
            {
                'title': 'RESTORE ORIGINAL',
                'desc': 'Backup\'tan geri yükle',
                'command': self.restore_original
            }
        ]
        
        for btn_data in buttons:
            self.create_minimal_button(
                parent,
                btn_data['title'],
                btn_data['desc'],
                btn_data['command']
            )
    
    def create_minimal_button(self, parent, title, description, command):
        """Minimal profesyonel buton"""
        # Ana container (hover için)
        btn_container = Frame(parent, bg=self.colors['card'], cursor='hand2')
        btn_container.pack(fill=tk.X, pady=(0, 12))
        
        # Border frame
        border_frame = Frame(
            btn_container,
            bg=self.colors['border'],
            highlightthickness=0
        )
        border_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # İçerik frame
        content_frame = Frame(
            border_frame,
            bg=self.colors['card'],
            highlightthickness=0
        )
        content_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Başlık
        title_label = tk.Label(
            content_frame,
            text=title,
            font=('Segoe UI', 11, 'bold'),
            fg=self.colors['text_white'],
            bg=self.colors['card'],
            anchor='w'
        )
        title_label.pack(fill=tk.X, padx=20, pady=(15, 5))
        
        # Açıklama
        desc_label = tk.Label(
            content_frame,
            text=description,
            font=('Segoe UI', 9),
            fg=self.colors['text_gray'],
            bg=self.colors['card'],
            anchor='w'
        )
        desc_label.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        # Event bindings
        def on_click(e):
            command()
        
        def on_enter(e):
            content_frame.config(bg=self.colors['card_hover'])
            title_label.config(bg=self.colors['card_hover'])
            desc_label.config(bg=self.colors['card_hover'])
        
        def on_leave(e):
            content_frame.config(bg=self.colors['card'])
            title_label.config(bg=self.colors['card'])
            desc_label.config(bg=self.colors['card'])
        
        # Bind events to all widgets
        for widget in [btn_container, border_frame, content_frame, title_label, desc_label]:
            widget.bind('<Button-1>', on_click)
            widget.bind('<Enter>', on_enter)
            widget.bind('<Leave>', on_leave)
    
    def create_log_panel(self, parent):
        """Log paneli - gerçek zamanlı log gösterimi"""
        # Başlık
        log_header = Frame(parent, bg=self.colors['bg'])
        log_header.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            log_header,
            text="ACTIVITY LOG",
            font=('Segoe UI', 11, 'bold'),
            fg=self.colors['text_gray'],
            bg=self.colors['bg']
        ).pack(side=tk.LEFT)
        
        # Clear butonu
        clear_btn = tk.Label(
            log_header,
            text="CLEAR",
            font=('Segoe UI', 9),
            fg=self.colors['text_dark_gray'],
            bg=self.colors['bg'],
            cursor='hand2'
        )
        clear_btn.pack(side=tk.RIGHT)
        clear_btn.bind('<Button-1>', lambda e: self.clear_log())
        clear_btn.bind('<Enter>', lambda e: clear_btn.config(fg=self.colors['text_white']))
        clear_btn.bind('<Leave>', lambda e: clear_btn.config(fg=self.colors['text_dark_gray']))
        
        # Log container
        log_container = Frame(parent, bg=self.colors['border'])
        log_container.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        log_inner = Frame(log_container, bg=self.colors['card'])
        log_inner.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Text widget + scrollbar (styled)
        scrollbar = ttk.Scrollbar(log_inner, style='Dark.Vertical.TScrollbar')
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 5), pady=5)
        
        self.log_text = Text(
            log_inner,
            bg=self.colors['card'],
            fg=self.colors['text_gray'],
            font=('Consolas', 9),
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            relief='flat',
            padx=15,
            pady=15,
            state=tk.DISABLED,
            cursor='arrow'
        )
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # Tag configs
        self.log_text.tag_config('info', foreground=self.colors['text_gray'])
        self.log_text.tag_config('success', foreground=self.colors['text_white'], font=('Consolas', 9, 'bold'))
        self.log_text.tag_config('error', foreground=self.colors['error'])
        self.log_text.tag_config('warning', foreground=self.colors['text_gray'])
        self.log_text.tag_config('header', foreground=self.colors['text_white'], font=('Consolas', 10, 'bold'))
        
        # İlk log
        self.append_log("System initialized. Ready for operations.", "info")
        self.append_log("Run as administrator for full functionality.", "warning")
    
    def create_footer(self, parent):
        """Footer alanı"""
        footer = Frame(parent, bg=self.colors['bg'])
        footer.pack(fill=tk.X, pady=(20, 0))
        
        # Ayırıcı çizgi
        separator = Frame(footer, bg=self.colors['border'], height=1)
        separator.pack(fill=tk.X, pady=(0, 15))
        
        # VM detection
        is_vm, vm_type = self.spoofer.detect_vm()
        status_text = f"Environment: {vm_type}"
        status_color = self.colors['text_dark_gray'] if not is_vm else self.colors['text_gray']
        
        tk.Label(
            footer,
            text=status_text,
            font=('Segoe UI', 9),
            fg=status_color,
            bg=self.colors['bg']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            footer,
            text="© 2025 HWID Spoofer Pro",
            font=('Segoe UI', 9),
            fg=self.colors['text_dark_gray'],
            bg=self.colors['bg']
        ).pack(side=tk.RIGHT)
    
    def append_log(self, message, level="info"):
        """Log ekle"""
        self.log_text.config(state=tk.NORMAL)
        
        # Timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.log_text.insert(tk.END, f"[{timestamp}] ", 'info')
        self.log_text.insert(tk.END, f"{message}\n", level)
        
        # Auto-scroll
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def clear_log(self):
        """Log temizle"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.append_log("Log cleared.", "info")
    
    def on_log(self, message, level="info"):
        """Hardware spoofer'dan gelen log callback"""
        # Thread-safe log ekleme
        self.root.after(0, lambda: self.append_log(message, level))
    
    def show_results_dialog(self, title, results):
        """Sonuç penceresini göster"""
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("650x450")
        dialog.configure(bg=self.colors['bg'])
        dialog.resizable(False, False)
        
        # Ana container
        container = Frame(dialog, bg=self.colors['bg'])
        container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Başlık
        tk.Label(
            container,
            text=title,
            font=('Segoe UI', 18, 'bold'),
            fg=self.colors['text_white'],
            bg=self.colors['bg']
        ).pack(pady=(0, 20))
        
        # Sonuç listesi container
        result_container = Frame(container, bg=self.colors['border'])
        result_container.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        result_inner = Frame(result_container, bg=self.colors['card'])
        result_inner.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Scrollbar ile text widget (styled)
        scrollbar = ttk.Scrollbar(result_inner, style='Dark.Vertical.TScrollbar')
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 5), pady=5)
        
        text_widget = Text(
            result_inner,
            bg=self.colors['card'],
            fg=self.colors['text_white'],
            font=('Consolas', 10),
            yscrollcommand=scrollbar.set,
            wrap=tk.WORD,
            relief='flat',
            padx=15,
            pady=15,
            state=tk.NORMAL
        )
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Sonuçları ekle
        success_count = 0
        fail_count = 0
        
        for name, success, detail in results:
            if success:
                success_count += 1
                text_widget.insert(tk.END, f"✓ {name}\n", 'success')
                text_widget.insert(tk.END, f"  {detail}\n\n", 'detail')
            else:
                fail_count += 1
                text_widget.insert(tk.END, f"✗ {name}\n", 'error')
                text_widget.insert(tk.END, f"  {detail}\n\n", 'detail')
        
        # Özet
        text_widget.insert(tk.END, "─" * 60 + "\n", 'separator')
        text_widget.insert(tk.END, f"SUMMARY\n", 'header')
        text_widget.insert(tk.END, f"Successful: {success_count}\n", 'success')
        text_widget.insert(tk.END, f"Failed: {fail_count}\n", 'error')
        
        # Tag yapılandırması
        text_widget.tag_config('success', foreground='#ffffff', font=('Consolas', 10, 'bold'))
        text_widget.tag_config('error', foreground='#666666', font=('Consolas', 10, 'bold'))
        text_widget.tag_config('detail', foreground='#8a8a8a')
        text_widget.tag_config('separator', foreground='#4a4a4a')
        text_widget.tag_config('header', foreground='#ffffff', font=('Consolas', 12, 'bold'))
        
        text_widget.config(state=tk.DISABLED)
        
        # Kapat butonu
        close_btn_frame = Frame(container, bg=self.colors['border'])
        close_btn_frame.pack(pady=(20, 0))
        
        close_btn_inner = Frame(close_btn_frame, bg=self.colors['card'], cursor='hand2')
        close_btn_inner.pack(padx=1, pady=1)
        
        close_btn = tk.Label(
            close_btn_inner,
            text="CLOSE",
            font=('Segoe UI', 11, 'bold'),
            fg=self.colors['text_white'],
            bg=self.colors['card'],
            padx=40,
            pady=12
        )
        close_btn.pack()
        
        def on_click(e):
            dialog.destroy()
        
        def on_enter(e):
            close_btn_inner.config(bg=self.colors['card_hover'])
            close_btn.config(bg=self.colors['card_hover'])
        
        def on_leave(e):
            close_btn_inner.config(bg=self.colors['card'])
            close_btn.config(bg=self.colors['card'])
        
        close_btn_inner.bind('<Button-1>', on_click)
        close_btn.bind('<Button-1>', on_click)
        close_btn.bind('<Enter>', on_enter)
        close_btn.bind('<Leave>', on_leave)
    
    def permanent_spoof(self):
        """Kalıcı spoof"""
        is_vm, vm_type = self.spoofer.detect_vm()
        vm_warning = ""
        if is_vm:
            vm_warning = f"\n\nVM detected ({vm_type})\nSome operations may fail."
        
        if messagebox.askyesno("Confirm Operation", 
                               "PERMANENT SPOOF\n\n"
                               "All hardware IDs will be permanently modified.\n"
                               "Original values will be backed up."
                               f"{vm_warning}\n\n"
                               "Continue?"):
            def run():
                try:
                    self.append_log("=== PERMANENT SPOOF STARTED ===", "header")
                    self.spoofer.spoof_permanent()
                    
                    results = self.spoofer.get_results()
                    self.root.after(0, lambda: self.show_results_dialog("Permanent Spoof - Results", results))
                    
                    success_count = sum(1 for _, success, _ in results if success)
                    
                    if success_count > 0:
                        self.append_log(f"Operation completed: {success_count}/{len(results)} successful", "success")
                        self.root.after(0, lambda: messagebox.showinfo("Completed", 
                                       f"Permanent spoof completed!\n\n"
                                       f"{success_count}/{len(results)} operations successful.\n\n"
                                       "Restart your computer for changes to take effect."))
                    else:
                        self.append_log("Operation failed: No successful changes", "error")
                        self.root.after(0, lambda: messagebox.showerror("Error", 
                                       "No operations succeeded!\n\nCheck the results window for details."))
                except Exception as e:
                    self.append_log(f"Exception: {str(e)}", "error")
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Unexpected error:\n{str(e)}"))
            
            threading.Thread(target=run, daemon=True).start()
    
    def temporary_spoof(self):
        """Geçici spoof"""
        is_vm, vm_type = self.spoofer.detect_vm()
        vm_warning = ""
        if is_vm:
            vm_warning = f"\n\nVM detected ({vm_type})\nSome operations may fail."
        
        if messagebox.askyesno("Confirm Operation", 
                               "TEMPORARY SPOOF\n\n"
                               "System Restore point will be created.\n"
                               "Hardware IDs will be modified.\n"
                               "You can restore using System Restore."
                               f"{vm_warning}\n\n"
                               "Continue?"):
            def run():
                try:
                    self.append_log("=== TEMPORARY SPOOF STARTED ===", "header")
                    self.spoofer.spoof_temporary()
                    
                    results = self.spoofer.get_results()
                    self.root.after(0, lambda: self.show_results_dialog("Temporary Spoof - Results", results))
                    
                    success_count = sum(1 for _, success, _ in results if success)
                    
                    if success_count > 0:
                        self.append_log(f"Operation completed: {success_count}/{len(results)} successful", "success")
                        self.root.after(0, lambda: messagebox.showinfo("Completed", 
                                       f"Temporary spoof completed!\n\n"
                                       f"{success_count}/{len(results)} operations successful.\n\n"
                                       "Use System Restore to revert changes."))
                    else:
                        self.append_log("Operation failed: No successful changes", "error")
                        self.root.after(0, lambda: messagebox.showerror("Error", 
                                       "No operations succeeded!\n\nCheck the results window for details."))
                except Exception as e:
                    self.append_log(f"Exception: {str(e)}", "error")
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Unexpected error:\n{str(e)}"))
            
            threading.Thread(target=run, daemon=True).start()
    
    def restore_original(self):
        """Orijinale dön"""
        backup_file = os.path.join(os.path.expanduser("~"), ".hwid_backup.json")
        
        if not os.path.exists(backup_file):
            self.append_log("Backup file not found", "error")
            messagebox.showerror("Error", 
                               "Backup file not found!\n\n"
                               "Original values were not saved.\n"
                               "Cannot restore.\n\n"
                               "Try System Restore instead.")
            return
        
        if messagebox.askyesno("Confirm Operation", 
                               "RESTORE ORIGINAL\n\n"
                               "Backed up original values will be restored.\n"
                               "This will modify the registry.\n\n"
                               "Continue?"):
            def run():
                try:
                    self.append_log("=== RESTORE OPERATION STARTED ===", "header")
                    
                    if self.spoofer.restore_from_backup():
                        self.append_log("Restore completed successfully", "success")
                        self.root.after(0, lambda: messagebox.showinfo("Completed", 
                                       "Restore successful!\n\n"
                                       "Original values have been restored.\n\n"
                                       "Restart your computer for changes to take effect."))
                    else:
                        self.append_log("Restore failed", "error")
                        self.root.after(0, lambda: messagebox.showerror("Error", 
                                       "Restore failed!\n\n"
                                       "Some values could not be restored.\n"
                                       "Check the log or use System Restore."))
                except Exception as e:
                    self.append_log(f"Exception: {str(e)}", "error")
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Unexpected error:\n{str(e)}"))
            
            threading.Thread(target=run, daemon=True).start()


def main():
    # Yönetici kontrolü
    if ctypes.windll.shell32.IsUserAnAdmin() == 0:
        messagebox.showerror("Yetki Hatası", 
                           "Bu uygulama yönetici yetkileri gerektirir!")
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        except:
            pass
        return
    
    root = tk.Tk()
    app = ProfessionalHWIDSpooferUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
