@echo off
setlocal
title Windows Embedded Standard 7 SP1 - offline image servicing
set target=
set medium=
for %%d in (C D E F G) do (
 if exist %%d:\Windows\System32\Config\SYSTEM set target=%%d:
 if exist %%d:\DS\install.wim set medium=%%d:
)
echo Found WES7 %target% and Microsoft DVD %medium%
if not "%target%"=="C:" goto fail
if not "%medium%"=="D:" goto fail
set drv=%~d0
md C:\Scratch
md C:\Leaf
copy /y %drv%\Leaf\*.exe C:\Leaf\
copy /y %drv%\Leaf\run.cmd C:\Leaf\
echo Preparing runtime on %target%
dism /image:C:\ /ScratchDir:C:\Scratch /LogPath:C:\deploy.log /Apply-Unattend:%drv%\packages.xml
if errorlevel 1 goto fail
echo Configuring locale
dism /image:C:\ /ScratchDir:C:\Scratch /LogPath:C:\locale.log /Set-AllIntl:en-US
if errorlevel 1 goto fail
md C:\Windows\Panther
copy /y %drv%\runtime.xml C:\Windows\Panther\Unattend.xml
bcdboot C:\Windows /s C:
if errorlevel 1 goto fail
%medium%\boot\bootsect.exe /nt60 C: /mbr
if errorlevel 1 goto fail
echo Ready to boot WES7 SP1
wpeutil reboot
exit /b
:fail
echo Setup failed at %time%
