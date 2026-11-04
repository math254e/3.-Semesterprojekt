from pathlib import Path
from queue import Queue
from threading import Event, Thread
import sys

# Locate the existing backend and shared protocol when running this file directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "pc" / "backend" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "shared"))

from backend.audio.dtmf_generator import DTMFGenerator
from backend.protocol.encoder import ProtocolEncoder

'''
$env:VIRTUAL_ENV = (Resolve-Path '..\Signalbehandling\.venv312').Path
$env:Path = "$env:VIRTUAL_ENV\Scripts;$env:Path"

python -c "import sys; print(sys.executable); import dtmf; print('dtmf imported successfully')"
python main.py
'''

def main():
    """Entry point for the threading system; workers will be added here."""
    pass


if __name__ == "__main__":
    main()

print("Program Started Successfully!")