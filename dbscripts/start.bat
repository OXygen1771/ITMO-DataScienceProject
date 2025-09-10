@echo off&setlocal
SET pg_folder="C:\Programs\PostgreSQL\17\bin"

cd /d %pg_folder%
pg_ctl.exe -D ..\data\ start

cmd /k
