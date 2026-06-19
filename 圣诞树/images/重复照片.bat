@echo off
setlocal enabledelayedexpansion

echo 开始循环复制...

REM 循环到200张
for /L %%i in (17,1,200) do (
    REM 
    set /a "num=%%i-1"
    set /a "src_idx=!num!%%16+1"
    
    REM 
    copy "!src_idx!.jpg" "%%i.jpg" >nul
)

echo 
pause