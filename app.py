# pyright: reportMissingImports=false, reportMissingModuleSource=false
import os
import sys
import subprocess

# Entry point wrapper for Streamlit dashboard
if __name__ == "__main__":
    frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "frontend", "app.py"))
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", frontend_path])
    except Exception:
        os.system(f'streamlit run "{frontend_path}"')
