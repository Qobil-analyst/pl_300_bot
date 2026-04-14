@echo off
echo Kutubxonalar tekshirilmoqda...
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m pip install -r requirements.txt
echo.
echo Bot ishga tushirilmoqda...
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" bot.py
pause
