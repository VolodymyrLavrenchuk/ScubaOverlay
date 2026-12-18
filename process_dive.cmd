@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

if "%~1"=="" (
    echo Usage: %~nx0 "C:\Path\To\DiveFolder"
    exit /b 1
)

set "BASE_DIR=%~1"
if "%BASE_DIR:~-1%"=="\" set "BASE_DIR=%BASE_DIR:~0,-1%"

set "LOG_DIR=%BASE_DIR%\log"
set "VIDEO_DIR=%BASE_DIR%\video"
set "PHOTO_DIR=%BASE_DIR%\photo"
set "OVERLAY_DIR=%BASE_DIR%\overlay"

:: Переходим в корень репозитория (где лежат src\, utils\, templates\)
pushd "%~dp0"

if not exist "%PHOTO_DIR%" mkdir "%PHOTO_DIR%"
if not exist "%OVERLAY_DIR%" mkdir "%OVERLAY_DIR%"

:: 1. Поиск CSV файла в подкаталоге log
set "CSV_FILE="
for %%F in ("%LOG_DIR%\*.csv") do (
    set "CSV_FILE=%%~fF"
    goto :found_csv
)
:found_csv

if defined CSV_FILE (
    echo [1/3] Found CSV: "!CSV_FILE!"
    py -X utf8 utils\make_chart.py "!CSV_FILE!" -o "%PHOTO_DIR%\dive_intro.png"
) else (
    echo [1/3] Warning: No CSV file found in "%LOG_DIR%"
)

:: 2. Поиск XML файла в подкаталоге log
set "XML_FILE="
for %%F in ("%LOG_DIR%\*.xml") do (
    set "XML_FILE=%%~fF"
    goto :found_xml
)
:found_xml

if not defined XML_FILE (
    echo [2/3] Error: No XML file found in "%LOG_DIR%"
    popd
    exit /b 1
)
echo [2/3] Found XML: "!XML_FILE!"

:: 3. Обработка всех .mp4 файлов в подкаталоге video
echo [3/3] Processing videos in "%VIDEO_DIR%"...
for %%V in ("%VIDEO_DIR%\*.mp4") do (
    set "VID_PATH=%%~fV"
    set "VID_NAME=%%~nV"
    echo --- Processing: "!VID_NAME!.mp4" ---

    py -X utf8 src\main.py --template templates\peregrine-tx.yaml --log "!XML_FILE!" --match-video "!VID_PATH!" --output "%OVERLAY_DIR%\!VID_NAME!-computer.mp4" --shearwater-date-format "%%d.%%m.%%Y %%H:%%M:%%S"

    py -X utf8 src\main.py --profile-template templates\profile-custom.yaml --log "!XML_FILE!" --match-video "!VID_PATH!" --output "%OVERLAY_DIR%\!VID_NAME!-profile.mp4" --shearwater-date-format "%%d.%%m.%%Y %%H:%%M:%%S"
)

popd
echo Done!
