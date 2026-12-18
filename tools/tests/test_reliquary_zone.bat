@echo off
setlocal
call "C:\BuildTools\VC\Auxiliary\Build\vcvars32.bat" >nul || exit /b 1
cd /d "%~dp0..\.."
if not defined FMT_INCLUDE set "FMT_INCLUDE=E:\EQ_Local_Dev\akk-stack\code\build\vcpkg_installed\x64-linux\include"
if not exist artifacts\reliquary mkdir artifacts\reliquary
cl /nologo /utf-8 /EHsc /std:c++17 /I"server-mods/code" /I"%FMT_INCLUDE%" tools\tests\reliquary_zone.cpp /Fo:artifacts\reliquary\ /Fe:artifacts\reliquary\relic-zone.exe || exit /b 1
artifacts\reliquary\relic-zone.exe
exit /b %errorlevel%
