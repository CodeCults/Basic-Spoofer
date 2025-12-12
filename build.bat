@echo off
title Master Spoofer - Otomatik Build Sistemi
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1

:: Script'in bulundugu dizine git (admin olarak yeniden baslatildiginda calisma dizini degismesin)
cd /d "%~dp0"

echo Master Spoofer - Otomatik Build Sistemi
echo ========================================
echo.
echo Calisma Dizini: %CD%
echo.

:: =====================================================
:: 0. ADMIN KONTROLÜ
:: =====================================================
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [!] Script admin olarak calismiyor.
    echo     Admin olarak yeniden baslatiliyor...
    powershell -Command "Start-Process -FilePath '%~f0' -WorkingDirectory '%~dp0' -Verb runAs"
    exit /b
)

:: =====================================================
:: 1. TEMIZLIK
:: =====================================================
echo [1/6] Eski build dosyalari temizleniyor...

if exist "build" rmdir /s /q build 2>nul
if exist "dist" rmdir /s /q dist 2>nul
if exist "masterspoofer" rmdir /s /q masterspoofer 2>nul
if exist "__pycache__" rmdir /s /q __pycache__ 2>nul

:: Spec dosyalarini agresif sekilde sil (izin hatasi onlemek icin)
if exist "masterspoofer.spec" (
    attrib -r -h -s "masterspoofer.spec" 2>nul
    del /f /q "masterspoofer.spec" 2>nul
)
if exist "MasterSpoofer.spec" (
    attrib -r -h -s "MasterSpoofer.spec" 2>nul
    del /f /q "MasterSpoofer.spec" 2>nul
)

if exist "requirements.txt" del /f /q requirements.txt 2>nul
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d" 2>nul
for /r . %%f in (*.pyc) do @if exist "%%f" del /q "%%f" 2>nul

echo     [OK] Temizlik tamamlandi.
echo.

:: =====================================================
:: 1.5. DOSYALARI GIZLE (BUILD BASLAMADAN ONCE)
:: =====================================================
echo [1.5/6] Gereksiz dosyalar gizleniyor...

if exist "launcher.pyw" attrib +h "launcher.pyw" 2>nul
if exist "lib" attrib +h "lib" /s /d 2>nul
if exist "app.manifest" attrib +h "app.manifest" 2>nul
if exist "README.txt" attrib +h "README.txt" 2>nul
if exist "WinUI3_Final.xaml" attrib +h "WinUI3_Final.xaml" 2>nul
if exist "hide_build_files.bat" del /f /q "hide_build_files.bat" 2>nul

echo     [OK] Dosyalar gizlendi (build sirasinda gorunmeyecek).
echo.

:: =====================================================
:: 2. PYTHON 3.11 KONTROL
:: =====================================================
echo [2/6] Python 3.11 kontrol ediliyor...

python --version 2>nul | find "3.11" >nul
if %errorLevel% equ 0 (
    echo     [OK] Python 3.11 zaten yuklu.
    goto CHECK_PIP
)

echo     Python 3.11 bulunamadi. Indiriliyor...

set PY_URL=https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe
set PY_FILE=python-3.11.9-amd64.exe

echo     Installer indiriliyor: %PY_URL%
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri '%PY_URL%' -OutFile '%PY_FILE%' -UseBasicParsing -ErrorAction Stop"
if %errorLevel% neq 0 (
    echo     [X] Python installer indirilemedi!
    pause
    exit /b
)

if not exist "%PY_FILE%" (
    echo     [X] Installer dosyasi indirilemedi!
    pause
    exit /b
)

echo     [OK] Installer indirildi.
echo     Python 3.11.9 kuruluyor (passive mode)...

start /wait %PY_FILE% /passive InstallAllUsers=1 PrependPath=1 Include_test=0

echo     Kurulum tamamlanmasi bekleniyor...
timeout /t 5 /nobreak >nul

python --version 2>nul | find "3.11" >nul
if %errorLevel% neq 0 (
    echo     [X] Python 3.11 kurulumu basarisiz!
    echo     Lutfen python-3.11.9-amd64.exe dosyasini manuel kurun.
    if exist "%PY_FILE%" del /f /q "%PY_FILE%" 2>nul
    pause
    exit /b
)

echo     [OK] Python 3.11 basariyla kuruldu.
if exist "%PY_FILE%" del /f /q "%PY_FILE%" 2>nul
echo.

:CHECK_PIP

:: =====================================================
:: 3. PIP VE PYINSTALLER KONTROL
:: =====================================================
echo [3/6] PyInstaller ve gerekli kutuphaneler kontrol ediliyor...

python -c "import PyInstaller" 2>nul
if %errorLevel% neq 0 (
    echo     PyInstaller bulunamadi. Yukleniyor...
    python -m pip install --upgrade pip >nul 2>&1
    pip install pyinstaller
    python -c "import PyInstaller" 2>nul
    if %errorLevel% neq 0 (
        echo     [X] PyInstaller yuklenemedi!
        pause
        exit /b
    )
)

echo     [OK] PyInstaller hazir.

:: Pillow kontrolu (grafik icin gerekli)
echo     Pillow kutuphanesi kontrol ediliyor...
python -c "import PIL" 2>nul
if %errorLevel% neq 0 (
    echo     Pillow bulunamadi. Yukleniyor...
    pip install pillow
    python -c "import PIL" 2>nul
    if %errorLevel% neq 0 (
        echo     [!] Pillow yuklenemedi ama devam ediliyor...
    ) else (
        echo     [OK] Pillow yuklendi.
    )
) else (
    echo     [OK] Pillow hazir.
)
echo.

:: =====================================================
:: 4. BUILD ISLEMI
:: =====================================================
echo [4/6] EXE derleniyor...

:: Dosya kontrolü (script dizininde)
if not exist "launcher.pyw" (
    echo     [X] launcher.pyw dosyasi bulunamadi!
    echo     Aranan konum: %CD%\launcher.pyw
    echo     Mevcut dosyalar:
    dir /b *.pyw *.py 2>nul
    pause
    exit /b
)

echo     [OK] launcher.pyw bulundu.

:: lib klasoru kontrolu
if not exist "lib" (
    echo     [X] lib\ klasoru bulunamadi!
    echo     lib\ klasorunun mevcut oldugundan emin olun.
    pause
    exit /b
)

:: lib klasorunde dosya var mi kontrol
dir /b "lib\*.py" >nul 2>&1
if %errorLevel% neq 0 (
    echo     [!] lib\ klasorunde Python dosyasi bulunamadi!
    echo     Devam ediliyor ama hata olabilir...
)

:: Build oncesi spec dosyalarini tekrar kontrol et ve sil (izin hatasi onlemek icin)
if exist "MasterSpoofer.spec" (
    echo     Eski MasterSpoofer.spec dosyasi temizleniyor...
    attrib -r -h -s "MasterSpoofer.spec" 2>nul
    del /f /q "MasterSpoofer.spec" 2>nul
    timeout /t 1 /nobreak >nul
)
if exist "masterspoofer.spec" (
    echo     Eski masterspoofer.spec dosyasi temizleniyor...
    attrib -r -h -s "masterspoofer.spec" 2>nul
    del /f /q "masterspoofer.spec" 2>nul
    timeout /t 1 /nobreak >nul
)

:: Build sirasinda olusan dosyalari gizleyen arka plan script olustur
echo @echo off > hide_build_files.bat
echo :LOOP >> hide_build_files.bat
echo if exist "build" attrib +h "build" /s /d 2^>nul >> hide_build_files.bat
echo if exist "MasterSpoofer.spec" attrib +h "MasterSpoofer.spec" 2^>nul >> hide_build_files.bat
echo if exist "masterspoofer.spec" attrib +h "masterspoofer.spec" 2^>nul >> hide_build_files.bat
echo timeout /t 1 /nobreak ^>nul 2^>nul >> hide_build_files.bat
echo if exist "build" goto LOOP >> hide_build_files.bat
echo exit >> hide_build_files.bat

:: Arka plan script'i baslat
start /min hide_build_files.bat

if exist "app.manifest" (
    echo     app.manifest ve lib klasoru ekleniyor...
    pyinstaller ^
        --name=MasterSpoofer ^
        --onefile ^
        --windowed ^
        --noconsole ^
        --manifest=app.manifest ^
        --add-data="lib;lib" ^
        --distpath=masterspoofer ^
        --workpath=build ^
        --hidden-import=ctypes ^
        --hidden-import=winreg ^
        --hidden-import=uuid ^
        --hidden-import=subprocess ^
        --hidden-import=threading ^
        --hidden-import=tkinter ^
        --hidden-import=tkinter.ttk ^
        --hidden-import=tkinter.messagebox ^
        --hidden-import=tkinter.scrolledtext ^
        --hidden-import=tkinter.font ^
        --hidden-import=PIL ^
        --hidden-import=PIL.Image ^
        --hidden-import=PIL.ImageDraw ^
        --hidden-import=PIL.ImageTk ^
        --hidden-import=json ^
        --hidden-import=datetime ^
        --hidden-import=sys ^
        --hidden-import=os ^
        --hidden-import=random ^
        --hidden-import=string ^
        --clean ^
        --noconfirm ^
        launcher.pyw
) else (
    echo     app.manifest bulunamadi, manifest olmadan derleniyor...
    pyinstaller ^
        --name=MasterSpoofer ^
        --onefile ^
        --windowed ^
        --noconsole ^
        --add-data="lib;lib" ^
        --distpath=masterspoofer ^
        --workpath=build ^
        --hidden-import=ctypes ^
        --hidden-import=winreg ^
        --hidden-import=uuid ^
        --hidden-import=subprocess ^
        --hidden-import=threading ^
        --hidden-import=tkinter ^
        --hidden-import=tkinter.ttk ^
        --hidden-import=tkinter.messagebox ^
        --hidden-import=tkinter.scrolledtext ^
        --hidden-import=tkinter.font ^
        --hidden-import=PIL ^
        --hidden-import=PIL.Image ^
        --hidden-import=PIL.ImageDraw ^
        --hidden-import=PIL.ImageTk ^
        --hidden-import=json ^
        --hidden-import=datetime ^
        --hidden-import=sys ^
        --hidden-import=os ^
        --hidden-import=random ^
        --hidden-import=string ^
        --clean ^
        --noconfirm ^
        launcher.pyw
)

:: Arka plan script'i durdur
taskkill /fi "WINDOWTITLE eq hide_build_files*" /f >nul 2>&1

:: Gecici hide script'i sil
if exist "hide_build_files.bat" del /f /q "hide_build_files.bat" 2>nul

:: Dosya yazma isleminin tamamlanmasini bekle
timeout /t 3 /nobreak >nul

if %errorLevel% neq 0 (
    echo.
    echo     ========================================
    echo     [X] DERLEME HATASI!
    echo     ========================================
    echo     PyInstaller bir hata ile karsilasti.
    echo     Yukaridaki hata mesajlarini inceleyin.
    echo.
    echo     Olasiliklar:
    echo     - Python modulleri eksik olabilir
    echo     - Pillow kutuphanesi kurulu degil olabilir
    echo     - launcher.pyw veya lib klasorunde sorun olabilir
    echo.
    echo     Cozum:
    echo     pip install pillow
    echo     ========================================
    echo.
    pause
    exit /b
)

:: =====================================================
:: 5. SONUÇ KONTROLÜ
:: =====================================================
echo.
echo [5/6] EXE kontrol ediliyor...

:: masterspoofer klasorunu kontrol et
if not exist "masterspoofer" (
    echo     [X] masterspoofer\ klasoru olusturulamadi!
    echo     PyInstaller basarisiz oldu. Yukaridaki hatalari kontrol edin.
    echo.
    pause
    exit /b
)

:: MasterSpoofer.exe dosyasini kontrol et (birkaç deneme yap)
set EXE_FOUND=0
for /L %%i in (1,1,5) do (
    if exist "masterspoofer\MasterSpoofer.exe" (
        set EXE_FOUND=1
        goto EXE_CHECK_DONE
    )
    echo     Deneme %%i/5: EXE bekleniyor...
    timeout /t 2 /nobreak >nul
)

:EXE_CHECK_DONE
if %EXE_FOUND%==0 (
    echo.
    echo     ========================================
    echo     [X] MasterSpoofer.exe olusturulamadi!
    echo     ========================================
    echo.
    echo     PyInstaller "completed successfully" dedi ama EXE bulunamadi.
    echo.
    echo     masterspoofer\ klasoru icerigi:
    dir "masterspoofer" 2>nul
    echo.
    echo     Olasiliklar:
    echo     - Antivirüs yazilimi EXE'yi silmis olabilir
    echo     - Dosya sistemi gecikme sorunu
    echo     - Gizleme script'i dosyayi etkilemis olabilir
    echo.
    echo     Cozum:
    echo     1. Antivirüs yazilimini gecici olarak kapatin
    echo     2. Windows Defender'da C:\spoofer\masterspoofer\ klasorunu istisna ekleyin
    echo     3. Build.bat'i tekrar calistirin
    echo.
    pause
    exit /b
)

echo     [OK] MasterSpoofer.exe basariyla olusturuldu!
echo.
echo     Dosya bilgileri:
dir "masterspoofer\MasterSpoofer.exe"
echo.
echo     Tam konum: %CD%\masterspoofer\MasterSpoofer.exe
echo.
echo     NOT: Eger goremiyorsaniz, Windows Explorer'da:
echo          Goruntule ^> Gizli ögeler (checkmark ekleyin)
echo.

:: =====================================================
:: 6. GECICI DOSYALARI TEMIZLE
:: =====================================================
echo [6/6] Gecici dosyalar temizleniyor...

:: build klasorunu kesinlikle sil
if exist "build" (
    echo     build\ klasoru siliniyor...
    timeout /t 1 /nobreak >nul
    rmdir /s /q "build" 2>nul
    if exist "build" (
        echo     Tekrar deneniyor...
        timeout /t 1 /nobreak >nul
        rmdir /s /q "build" 2>nul
    )
)

:: spec dosyalarini kesinlikle sil
if exist "MasterSpoofer.spec" (
    echo     MasterSpoofer.spec dosyasi siliniyor...
    del /f /q "MasterSpoofer.spec" 2>nul
    if exist "MasterSpoofer.spec" (
        attrib -h "MasterSpoofer.spec" 2>nul
        del /f /q "MasterSpoofer.spec" 2>nul
    )
)
if exist "masterspoofer.spec" (
    echo     masterspoofer.spec dosyasi siliniyor...
    del /f /q "masterspoofer.spec" 2>nul
    if exist "masterspoofer.spec" (
        attrib -h "masterspoofer.spec" 2>nul
        del /f /q "masterspoofer.spec" 2>nul
    )
)

:: dist klasorunu sil
if exist "dist" (
    echo     dist\ klasoru siliniyor...
    rmdir /s /q "dist" 2>nul
)

echo     [OK] Temizlik tamamlandi.
echo     NOT: Tum gereksiz dosyalar zaten gizli (build baslamadan once gizlendi).
echo     NOT: Kodlar exe icinde paketlendi, gorunmuyor.
echo.

:: =====================================================
:: FINAL
:: =====================================================
echo ========================================
echo ✔ Build Tamamlandi!
echo ========================================
echo.
echo Final EXE Dosyasi:
echo %CD%\masterspoofer\MasterSpoofer.exe
echo.
echo NOT: masterspoofer\ klasorundeki MasterSpoofer.exe dosyasini
echo       istediginiz yere tasiyabilirsiniz. Tek basina calisir,
echo       baska dosyaya ihtiyac yoktur. lib\ klasoru ve launcher.pyw
echo       gizlendi, kodlar exe icinde paketlendi.
echo.
pause
exit /b

