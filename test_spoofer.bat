@echo off
title HWID Spoofer - Test Script
chcp 65001 >nul 2>&1

echo ================================================
echo     HWID SPOOFER - TEST SCRIPT
echo ================================================
echo.

:: Admin kontrolü
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [X] Bu script yönetici olarak çalıştırılmalı!
    echo     Yeniden başlatılıyor...
    powershell -Command "Start-Process -FilePath '%~f0' -Verb runAs"
    exit /b
)

echo [OK] Yönetici yetkileri mevcut.
echo.

echo ================================================
echo     SPOOF ÖNCESİ DEĞERLER
echo ================================================
echo.

echo 1. MAC Adresleri (Tüm ağ kartları)
echo.
powershell -Command "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | Select-Object Name, MacAddress, Status | Format-Table -AutoSize"
echo.
echo.

echo 2. HWID / UUID (Anakart UUID)
echo.
wmic csproduct get UUID
echo.
echo.

echo 3. Disk Serial Number (C: sürücüsü)
echo.
wmic diskdrive get SerialNumber
echo.
echo.

echo 4. SMBIOS UUID (BIOS UUID)
echo.
wmic path win32_computersystemproduct get UUID
echo.
echo.

echo 5. Volume Serial Number (C:)
echo.
wmic volume where "DriveLetter='C:'" get VolumeSerialNumber
echo.
echo.

echo 6. Machine GUID (Registry)
reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Cryptography" /v MachineGuid
echo.

echo 7. Processor ID
echo.
wmic cpu get ProcessorId
echo.

echo ================================================
echo     BİTTİ
echo ================================================
echo.
echo Bu değerleri bir yere kaydedin.
echo Spoof işleminden sonra tekrar çalıştırıp
echo değişiklikleri karşılaştırabilirsiniz.
echo.
pause

