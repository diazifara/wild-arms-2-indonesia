@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
title Wild Arms 2 (USA) Indonesia - Rebuild ^& Inject CD Image PS1
pushd "%~dp0"

echo ======================================================================
echo   Wild Arms 2 (USA) Indonesia - Rebuild ^& Inject CD Image PS1
echo   Pengganti Otomatis "Import File" CDMage (MODE2/2352 + EDC/ECC)
echo ======================================================================
echo.

set "DISC1=Wild Arms 2 (USA) (Disc 1).bin"
set "DISC2=Wild Arms 2 (USA) (Disc 2).bin"
set "PATCH=WA2_ID_PATCH_FILES_v0.9.9_QA.zip"
set "CDMAGE=CDmage.exe"

if not exist "!DISC1!" (
    set /p "DISC1=Masukkan nama/path file Disc 1 (.bin): "
)
if not exist "!DISC2!" (
    set /p "DISC2=Masukkan nama/path file Disc 2 (.bin) [Kosongkan jika hanya Disc 1]: "
)

echo Pilih mode eksekusi:
echo   [1] Inject langsung file patch ZIP ke Disc 1 ^& Disc 2 (Cepat - Rekomendasi)
echo   [2] Rebuild penuh dari JSON (wa2_strings_all_id.json + extra_translations.json) lalu Inject
echo   [3] Verifikasi EDC/ECC file hasil inject di folder output_id
echo.
set /p "MODE=Pilihan (1/2/3): "

set "DISC2_ARG="
if not "!DISC2!"=="" (
    if exist "!DISC2!" set "DISC2_ARG=--disc2 "!DISC2!""
)

set "CDMAGE_ARG="
if exist "!CDMAGE!" set "CDMAGE_ARG=--cdmage "!CDMAGE!""

if "!MODE!"=="1" goto MODE1
if "!MODE!"=="2" goto MODE2
if "!MODE!"=="3" goto MODE3
echo Pilihan tidak valid.
goto END

:MODE1
python rebuild_and_inject_wa2.py --disc1 "!DISC1!" !DISC2_ARG! --patch-dir "!PATCH!" !CDMAGE_ARG!
goto END

:MODE2
python rebuild_and_inject_wa2.py --disc1 "!DISC1!" !DISC2_ARG! --rebuild-from-json !CDMAGE_ARG!
goto END

:MODE3
python rebuild_and_inject_wa2.py --verify-only --disc1 "output_id\Wild Arms 2 (USA) (Disc 1)_ID.bin" --disc2 "output_id\Wild Arms 2 (USA) (Disc 2)_ID.bin"
goto END

:END
echo.
popd
pause
