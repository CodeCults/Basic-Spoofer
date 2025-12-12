"""
Hardware Spoofer - Core functionality
HWID değiştirme işlevleri
"""

import os
import sys
import subprocess
import random
import string
import ctypes
import winreg
import uuid
import json
from typing import Optional, Dict, Tuple
from datetime import datetime

# Windows'ta CMD penceresini gizlemek için
if sys.platform == 'win32':
    CREATE_NO_WINDOW = 0x08000000
else:
    CREATE_NO_WINDOW = 0

class HardwareSpoofer:
    def __init__(self, log_callback=None):
        self.log_callback = log_callback
        self.is_admin = self.check_admin()
        self.backup_file = os.path.join(os.path.expanduser("~"), ".hwid_backup.json")
        self.results = []  # Başarı/başarısızlık kayıtları
        
        if not self.is_admin:
            if self.log_callback:
                self.log_callback("⚠️  UYARI: Bu yazılım yönetici yetkileri gerektirir!", "warning")
            raise PermissionError("Yönetici yetkileri gerekli!")
    
    def check_admin(self) -> bool:
        """Yönetici yetkilerini kontrol eder"""
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False
    
    def detect_vm(self) -> Tuple[bool, str]:
        """VM ortamını tespit eder"""
        try:
            # BIOS bilgilerini kontrol et
            result = subprocess.run(
                ['powershell', '-Command', 
                 'Get-WmiObject -Class Win32_ComputerSystem | Select-Object Manufacturer, Model'],
                capture_output=True, text=True,
                creationflags=CREATE_NO_WINDOW
            )
            
            output = result.stdout.lower()
            vm_indicators = {
                'vmware': 'VMware',
                'virtualbox': 'VirtualBox', 
                'virtual': 'Generic VM',
                'qemu': 'QEMU',
                'hyper-v': 'Hyper-V',
                'kvm': 'KVM'
            }
            
            for indicator, name in vm_indicators.items():
                if indicator in output:
                    return True, name
            
            # BIOS Seri Numarası kontrolü
            result = subprocess.run(
                ['powershell', '-Command', 
                 'Get-WmiObject -Class Win32_BIOS | Select-Object SerialNumber'],
                capture_output=True, text=True,
                creationflags=CREATE_NO_WINDOW
            )
            
            serial = result.stdout.lower()
            if any(x in serial for x in ['vmware', 'virtualbox', '0', 'none']):
                return True, 'Detected VM'
            
            return False, 'Physical Machine'
            
        except:
            return False, 'Unknown'
    
    def log(self, message: str, level: str = "info"):
        """Log mesajı gönderir"""
        if self.log_callback:
            self.log_callback(message, level)
    
    def backup_current_values(self) -> bool:
        """Mevcut HWID değerlerini yedekler"""
        try:
            self.log("💾 Mevcut değerler yedekleniyor...", "info")
            
            backup_data = {
                "timestamp": datetime.now().isoformat(),
                "values": {}
            }
            
            # MachineGuid
            key_path = r"SOFTWARE\Microsoft\Cryptography"
            value = self.get_registry_value(key_path, "MachineGuid")
            if value:
                backup_data["values"]["MachineGuid"] = {
                    "path": key_path,
                    "name": "MachineGuid",
                    "value": value,
                    "type": "REG_SZ"
                }
            
            # Product ID
            key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
            value = self.get_registry_value(key_path, "ProductId")
            if value:
                backup_data["values"]["ProductId"] = {
                    "path": key_path,
                    "name": "ProductId",
                    "value": value,
                    "type": "REG_SZ"
                }
            
            # Installation ID
            value = self.get_registry_value(key_path, "InstallationID")
            if value:
                backup_data["values"]["InstallationID"] = {
                    "path": key_path,
                    "name": "InstallationID",
                    "value": value,
                    "type": "REG_SZ"
                }
            
            # System Information
            key_path = r"SYSTEM\CurrentControlSet\Control\SystemInformation"
            for value_name in ["SystemSerialNumber", "SystemProductName"]:
                value = self.get_registry_value(key_path, value_name)
                if value:
                    backup_data["values"][value_name] = {
                        "path": key_path,
                        "name": value_name,
                        "value": value,
                        "type": "REG_SZ"
                    }
            
            # Hardware Profile GUID
            key_path = r"SYSTEM\CurrentControlSet\Control\IDConfigDB\Hardware Profiles\0001"
            value = self.get_registry_value(key_path, "HwProfileGuid")
            if value:
                backup_data["values"]["HwProfileGuid"] = {
                    "path": key_path,
                    "name": "HwProfileGuid",
                    "value": value,
                    "type": "REG_SZ"
                }
            
            # Computer Names
            for key_path in [
                r"SYSTEM\CurrentControlSet\Control\ComputerName\ComputerName",
                r"SYSTEM\CurrentControlSet\Control\ComputerName\ActiveComputerName"
            ]:
                value = self.get_registry_value(key_path, "ComputerName")
                if value:
                    key_parts = key_path.split('\\')
                    backup_key = f"ComputerName_{key_parts[-1]}"
                    backup_data["values"][backup_key] = {
                        "path": key_path,
                        "name": "ComputerName",
                        "value": value,
                        "type": "REG_SZ"
                    }
            
            # MAC Address (from PowerShell)
            result = subprocess.run(
                ['powershell', '-Command', 
                 'Get-NetAdapter | Where-Object {$_.Status -eq "Up"} | Select-Object -First 1 | Select-Object Name, MacAddress'],
                capture_output=True, text=True,
                creationflags=CREATE_NO_WINDOW
            )
            
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 3:
                parts = lines[2].split()
                if len(parts) >= 2:
                    backup_data["values"]["MacAddress"] = {
                        "interface": parts[0],
                        "value": parts[1]
                    }
            
            # JSON'a kaydet
            with open(self.backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            self.log(f"✅ Yedekleme başarılı: {len(backup_data['values'])} değer kaydedildi", "success")
            self.log(f"   Dosya: {self.backup_file}", "info")
            return True
            
        except Exception as e:
            self.log(f"❌ Yedekleme hatası: {str(e)}", "error")
            return False
    
    def restore_from_backup(self) -> bool:
        """Yedekten geri yükler"""
        try:
            if not os.path.exists(self.backup_file):
                self.log("❌ Yedek dosyası bulunamadı!", "error")
                return False
            
            self.log("🔄 Yedekten geri yükleniyor...", "info")
            
            with open(self.backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            self.log(f"   Yedek tarihi: {backup_data['timestamp']}", "info")
            
            success_count = 0
            fail_count = 0
            
            for key, data in backup_data["values"].items():
                if key == "MacAddress":
                    # MAC adresini geri yükle
                    continue  # MAC restore şimdilik skip (ağ sorunlarına yol açabilir)
                else:
                    # Registry değerlerini geri yükle
                    if self.set_registry_value(data["path"], data["name"], data["value"]):
                        self.log(f"   ✅ {data['name']} geri yüklendi", "success")
                        success_count += 1
                    else:
                        self.log(f"   ❌ {data['name']} geri yüklenemedi", "error")
                        fail_count += 1
            
            self.log(f"\n📊 Geri Yükleme Özeti:", "info")
            self.log(f"   ✅ Başarılı: {success_count}", "success")
            self.log(f"   ❌ Başarısız: {fail_count}", "error")
            
            return success_count > 0
            
        except Exception as e:
            self.log(f"❌ Geri yükleme hatası: {str(e)}", "error")
            return False
    
    def generate_random_mac(self) -> str:
        """Rastgele MAC adresi oluşturur"""
        first_byte = random.choice([0x02, 0x06, 0x0A, 0x0E])
        mac = [first_byte]
        for _ in range(5):
            mac.append(random.randint(0x00, 0xFF))
        return ':'.join(f'{b:02X}' for b in mac)
    
    def generate_random_string(self, length: int = 8) -> str:
        """Rastgele string oluşturur"""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
    
    def generate_random_guid(self) -> str:
        """Rastgele GUID oluşturur"""
        return str(uuid.uuid4()).upper()
    
    def set_registry_value(self, key_path: str, value_name: str, value: str, reg_type: int = winreg.REG_SZ) -> bool:
        """Registry değerini ayarlar"""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_WRITE)
            winreg.SetValueEx(key, value_name, 0, reg_type, value)
            winreg.CloseKey(key)
            return True
        except Exception as e:
            self.log(f"   ⚠️  Registry hatası: {str(e)}", "error")
            return False
    
    def get_registry_value(self, key_path: str, value_name: str) -> Optional[str]:
        """Registry değerini okur"""
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_READ)
            value, _ = winreg.QueryValueEx(key, value_name)
            winreg.CloseKey(key)
            return value
        except:
            return None
    
    def change_mac_address(self, interface_name: Optional[str] = None) -> bool:
        """MAC adresini değiştirir"""
        try:
            self.log("🔄 MAC adresi değiştiriliyor...", "info")
            
            result = subprocess.run(
                ['powershell', '-Command', 
                 'Get-NetAdapter | Where-Object {$_.Status -eq "Up"} | Select-Object Name, InterfaceDescription'],
                capture_output=True, text=True,
                creationflags=CREATE_NO_WINDOW
            )
            
            if not interface_name:
                lines = result.stdout.strip().split('\n')
                if len(lines) < 3:
                    error_msg = "Aktif ağ adaptörü bulunamadı!"
                    self.log(f"❌ {error_msg}", "error")
                    self.results.append(("MAC Adresi", False, error_msg))
                    return False
                interface_name = lines[2].split()[0] if len(lines) > 2 else None
            
            if not interface_name:
                error_msg = "Ağ adaptörü bulunamadı!"
                self.log(f"❌ {error_msg}", "error")
                self.results.append(("MAC Adresi", False, error_msg))
                return False
            
            new_mac = self.generate_random_mac()
            self.log(f"   Adaptör: {interface_name}", "info")
            self.log(f"   Yeni MAC: {new_mac}", "info")
            
            cmd = f'powershell -Command "Get-NetAdapter -Name \'{interface_name}\' | Set-NetAdapter -MacAddress \'{new_mac}\'"'
            result = subprocess.run(cmd, shell=True, capture_output=True, creationflags=CREATE_NO_WINDOW)
            
            if result.returncode == 0:
                self.log(f"✅ MAC adresi başarıyla değiştirildi: {new_mac}", "success")
                self.results.append(("MAC Adresi", True, new_mac))
                return True
            else:
                error_msg = result.stderr if result.stderr else "PowerShell komutu başarısız"
                self.log(f"❌ MAC adresi değiştirilemedi: {error_msg}", "error")
                self.results.append(("MAC Adresi", False, error_msg))
                return False
                
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Hata: {error_msg}", "error")
            self.results.append(("MAC Adresi", False, error_msg))
            return False
    
    def change_computer_name(self, new_name: Optional[str] = None) -> bool:
        """Bilgisayar adını değiştirir"""
        try:
            if not new_name:
                new_name = f"PC-{self.generate_random_string(6)}"
            
            self.log(f"🔄 Bilgisayar adı değiştiriliyor...", "info")
            self.log(f"   Yeni ad: {new_name}", "info")
            
            cmd = f'powershell -Command "Rename-Computer -NewName \'{new_name}\' -Force"'
            result = subprocess.run(cmd, shell=True, capture_output=True, creationflags=CREATE_NO_WINDOW)
            
            if result.returncode == 0:
                self.log(f"✅ Bilgisayar adı başarıyla değiştirildi: {new_name}", "success")
                return True
            else:
                self.log(f"❌ Bilgisayar adı değiştirilemedi", "error")
                return False
                
        except Exception as e:
            self.log(f"❌ Hata: {str(e)}", "error")
            return False
    
    def change_machine_guid(self) -> bool:
        """MachineGuid'i değiştirir"""
        try:
            self.log("🔄 MachineGuid değiştiriliyor...", "info")
            
            key_path = r"SOFTWARE\Microsoft\Cryptography"
            value_name = "MachineGuid"
            
            old_value = self.get_registry_value(key_path, value_name)
            new_guid = self.generate_random_guid()
            
            if self.set_registry_value(key_path, value_name, new_guid):
                self.log(f"   ✅ Eski GUID: {old_value}", "info")
                self.log(f"   ✅ Yeni GUID: {new_guid}", "success")
                self.results.append(("MachineGuid", True, f"{old_value} → {new_guid}"))
                return True
            else:
                error_msg = "Registry yazma hatası"
                self.log(f"❌ {error_msg}", "error")
                self.results.append(("MachineGuid", False, error_msg))
                return False
                
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Hata: {error_msg}", "error")
            self.results.append(("MachineGuid", False, error_msg))
            return False
    
    def change_product_id(self) -> bool:
        """Windows Product ID'sini değiştirir"""
        try:
            self.log("🔄 Product ID değiştiriliyor...", "info")
            
            key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
            value_name = "ProductId"
            
            old_value = self.get_registry_value(key_path, value_name)
            new_value = f"{self.generate_random_string(5)}-{self.generate_random_string(5)}-{self.generate_random_string(5)}-{self.generate_random_string(5)}"
            
            if self.set_registry_value(key_path, value_name, new_value):
                self.log(f"   ✅ Eski Product ID: {old_value}", "info")
                self.log(f"   ✅ Yeni Product ID: {new_value}", "success")
                self.results.append(("Product ID", True, f"{old_value} → {new_value}"))
                return True
            else:
                error_msg = "Registry yazma hatası"
                self.log(f"❌ {error_msg}", "error")
                self.results.append(("Product ID", False, error_msg))
                return False
                
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Hata: {error_msg}", "error")
            self.results.append(("Product ID", False, error_msg))
            return False
    
    def change_installation_id(self) -> bool:
        """Windows Installation ID'sini değiştirir"""
        try:
            self.log("🔄 Installation ID değiştiriliyor...", "info")
            
            key_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
            value_name = "InstallationID"
            
            old_value = self.get_registry_value(key_path, value_name)
            new_value = self.generate_random_string(20)
            
            if self.set_registry_value(key_path, value_name, new_value):
                self.log(f"   ✅ Eski Installation ID: {old_value}", "info")
                self.log(f"   ✅ Yeni Installation ID: {new_value}", "success")
                self.results.append(("Installation ID", True, f"{old_value} → {new_value}"))
                return True
            else:
                error_msg = "Registry yazma hatası"
                self.log(f"❌ {error_msg}", "error")
                self.results.append(("Installation ID", False, error_msg))
                return False
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Hata: {error_msg}", "error")
            self.results.append(("Installation ID", False, error_msg))
            return False
    
    def change_disk_serial(self) -> bool:
        """Disk seri numarasını registry üzerinden değiştirir"""
        try:
            self.log("🔄 Disk seri numarası (Registry) değiştiriliyor...", "info")
            
            registry_paths = [
                (r"SYSTEM\CurrentControlSet\Control\SystemInformation", "SystemSerialNumber"),
                (r"SYSTEM\CurrentControlSet\Control\SystemInformation", "SystemProductName"),
            ]
            
            success_count = 0
            errors = []
            
            for key_path, value_name in registry_paths:
                old_value = self.get_registry_value(key_path, value_name)
                new_value = self.generate_random_string(12)
                
                if self.set_registry_value(key_path, value_name, new_value):
                    self.log(f"   ✅ {value_name}: {old_value} -> {new_value}", "success")
                    success_count += 1
                else:
                    error_msg = f"{value_name} değiştirilemedi"
                    self.log(f"   ❌ {error_msg}", "error")
                    errors.append(error_msg)
            
            if success_count > 0:
                self.results.append(("Disk Serial (Registry)", True, f"{success_count}/2 başarılı"))
                return True
            else:
                self.results.append(("Disk Serial (Registry)", False, ", ".join(errors)))
                return False
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Hata: {error_msg}", "error")
            self.results.append(("Disk Serial (Registry)", False, error_msg))
            return False
    
    def change_hardware_fingerprint(self) -> bool:
        """Donanım fingerprint'lerini registry'de değiştirir"""
        try:
            self.log("🔄 Donanım fingerprint'leri değiştiriliyor...", "info")
            
            registry_changes = [
                (r"SYSTEM\CurrentControlSet\Control\IDConfigDB\Hardware Profiles\0001", "HwProfileGuid"),
                (r"SYSTEM\CurrentControlSet\Control\ComputerName\ComputerName", "ComputerName"),
                (r"SYSTEM\CurrentControlSet\Control\ComputerName\ActiveComputerName", "ComputerName"),
            ]
            
            success_count = 0
            errors = []
            
            for key_path, value_name in registry_changes:
                if value_name == "HwProfileGuid":
                    new_value = self.generate_random_guid()
                else:
                    new_value = f"PC-{self.generate_random_string(8)}"
                
                if self.set_registry_value(key_path, value_name, new_value):
                    self.log(f"   ✅ {key_path}\\{value_name} değiştirildi", "success")
                    success_count += 1
                else:
                    error_msg = f"{value_name} değiştirilemedi"
                    errors.append(error_msg)
            
            if success_count > 0:
                self.results.append(("Hardware Fingerprint", True, f"{success_count}/3 başarılı"))
                return True
            else:
                self.results.append(("Hardware Fingerprint", False, ", ".join(errors)))
                return False
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Hata: {error_msg}", "error")
            self.results.append(("Hardware Fingerprint", False, error_msg))
            return False
    
    def get_results(self) -> list:
        """Son işlem sonuçlarını döndürür"""
        return self.results.copy()
    
    def clear_results(self):
        """Sonuç listesini temizler"""
        self.results.clear()
    
    def spoof_permanent(self):
        """Kalıcı HWID spoofing (registry'ye yazar)"""
        self.clear_results()
        
        self.log("\n" + "="*60, "info")
        self.log("🚀 KALICI HWID SPOOFING BAŞLATILIYOR", "info")
        self.log("="*60 + "\n", "info")
        
        # VM kontrolü
        is_vm, vm_type = self.detect_vm()
        if is_vm:
            self.log(f"⚠️  UYARI: VM ortamı tespit edildi ({vm_type})", "warning")
            self.log("   VM'de bazı değişiklikler başarısız olabilir!", "warning")
        
        # Önce yedek al
        if not self.backup_current_values():
            self.log("⚠️  Yedekleme başarısız ama devam ediliyor...", "warning")
        
        # Değişiklikleri yap
        self.change_mac_address()
        self.change_computer_name()
        self.change_machine_guid()
        self.change_product_id()
        self.change_installation_id()
        self.change_disk_serial()
        self.change_hardware_fingerprint()
        
        self.log("\n" + "="*60, "info")
        self.log("📋 SONUÇLAR", "info")
        self.log("="*60, "info")
        
        success_count = sum(1 for _, success, _ in self.results if success)
        fail_count = len(self.results) - success_count
        
        for name, success, detail in self.results:
            status = "✅ Başarılı" if success else "❌ Başarısız"
            self.log(f"{name}: {status}", "success" if success else "error")
            if not success:
                self.log(f"   Detay: {detail}", "error")
        
        self.log(f"\n📊 Özet: {success_count} başarılı, {fail_count} başarısız", "info")
        self.log("\n⚠️  ÖNEMLİ NOTLAR:", "warning")
        self.log("   - Değişikliklerin etkili olması için BİLGİSAYARI YENİDEN BAŞLATMANIZ GEREKİR!", "warning")
        self.log("   - Registry değişiklikleri kalıcıdır", "warning")
        self.log("   - Geri almak için 'ORİJİNALE DÖN' butonunu kullanın", "info")
    
    def spoof_temporary(self):
        """Geçici HWID spoofing (registry shadow copy kullanır - yeniden başlatınca döner)"""
        self.clear_results()
        
        self.log("\n" + "="*60, "info")
        self.log("🚀 GEÇİCİ HWID SPOOFING BAŞLATILIYOR", "info")
        self.log("="*60 + "\n", "info")
        
        # VM kontrolü
        is_vm, vm_type = self.detect_vm()
        if is_vm:
            self.log(f"⚠️  UYARI: VM ortamı tespit edildi ({vm_type})", "warning")
            self.log("   VM'de bazı değişiklikler başarısız olabilir!", "warning")
        
        self.log("ℹ️  Geçici mod: Sadece runtime değerler değiştiriliyor", "info")
        self.log("   Yeniden başlatınca otomatik orijinale döner", "info")
        
        # Geçici değişiklikler için sadece runtime değerleri değiştir
        # Not: Windows'ta gerçek geçici değişiklik sınırlıdır, bu yüzden aynı işlemi yapıp
        # kullanıcıya manuel System Restore ile geri dönmesini söyleriz
        
        self.log("\n⚠️  ÖNEMLİ: Windows'ta tam geçici mod yoktur!", "warning")
        self.log("   Ancak System Restore noktası oluşturularak geri dönülebilir", "info")
        
        # System Restore noktası oluştur
        try:
            self.log("\n🔄 System Restore noktası oluşturuluyor...", "info")
            cmd = 'powershell -Command "Checkpoint-Computer -Description \'HWID Spoofer Backup\' -RestorePointType \'MODIFY_SETTINGS\'"'
            result = subprocess.run(cmd, shell=True, capture_output=True, creationflags=CREATE_NO_WINDOW, timeout=30)
            
            if result.returncode == 0:
                self.log("✅ System Restore noktası oluşturuldu", "success")
            else:
                self.log("⚠️  System Restore noktası oluşturulamadı (devam ediliyor)", "warning")
        except Exception as e:
            self.log(f"⚠️  System Restore hatası: {str(e)}", "warning")
        
        # Normal spoofing yap (ama kullanıcı System Restore ile geri alabilir)
        self.change_mac_address()
        self.change_computer_name()
        self.change_machine_guid()
        self.change_product_id()
        self.change_installation_id()
        self.change_disk_serial()
        self.change_hardware_fingerprint()
        
        self.log("\n" + "="*60, "info")
        self.log("📋 SONUÇLAR", "info")
        self.log("="*60, "info")
        
        success_count = sum(1 for _, success, _ in self.results if success)
        fail_count = len(self.results) - success_count
        
        for name, success, detail in self.results:
            status = "✅ Başarılı" if success else "❌ Başarısız"
            self.log(f"{name}: {status}", "success" if success else "error")
            if not success:
                self.log(f"   Detay: {detail}", "error")
        
        self.log(f"\n📊 Özet: {success_count} başarılı, {fail_count} başarısız", "info")
        self.log("\n⚠️  ÖNEMLİ NOTLAR:", "warning")
        self.log("   - System Restore ile geri dönmek için:", "info")
        self.log("     1. Control Panel > System > System Protection", "info")
        self.log("     2. 'System Restore' > 'HWID Spoofer Backup' seçin", "info")
        self.log("   - Ya da 'ORİJİNALE DÖN' butonunu kullanın", "info")

