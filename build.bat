@echo off
cd /d "%~dp0"
asm6809-2.17-w64\asm6809.exe -B -o game.bin -l game.lst game.asm || exit /b 1
python build.py --all || exit /b 1
copy /y "K7\Boulder_Dash_1_D1.k7" GDash_PC128.k7 >nul
