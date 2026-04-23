# Virtual Environment Setup Guide

## Virtual Environment Created ✓

A Python virtual environment has been created in the `venv/` directory with all dependencies installed.

## Activating the Virtual Environment

### Windows PowerShell
```powershell
.\venv\Scripts\Activate.ps1
```

### Windows Command Prompt
```cmd
.\venv\Scripts\activate.bat
```

### Git Bash / WSL
```bash
source venv/Scripts/activate
```

## Installing Dependencies

If you need to reinstall dependencies:
```bash
pip install -r requirements.txt
```

Or using the project configuration:
```bash
pip install openai>=2.15.0
```

## Deactivating the Virtual Environment

When you're done working:
```bash
deactivate
```

## Notes

- The virtual environment is already in `.gitignore` and won't be committed
- Python version: 3.14.2
- Main dependency: openai>=2.15.0
- All dependencies are listed in `requirements.txt`
