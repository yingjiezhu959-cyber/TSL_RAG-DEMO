@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m streamlit run app_file_uploader.py --server.port 8502

