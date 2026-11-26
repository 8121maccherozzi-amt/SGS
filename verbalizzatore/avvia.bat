@echo off
REM Avvia la finestra del Verbalizzatore (Windows). Impostare prima HF_TOKEN e ANTHROPIC_API_KEY.
cd /d "%~dp0"
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe -m verbalizzatore %*
) else (
  python -m verbalizzatore %*
)
