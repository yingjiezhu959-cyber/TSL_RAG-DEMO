@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m streamlit run app_qa.py --server.port 8501

