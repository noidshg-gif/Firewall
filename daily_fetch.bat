@echo off
REM Daily Product Fetch Script for Windows
REM This script should be run daily via Windows Task Scheduler

cd /d "C:\Users\FireWaLL\Desktop\python2"
python manage.py fetch_all_stores --search-term "iPhone" --max-pages 3

REM Optional: Log to file
REM python manage.py fetch_all_stores --search-term "iPhone" --max-pages 3 >> daily_fetch.log 2>&1

echo Daily fetch completed at %date% %time%

