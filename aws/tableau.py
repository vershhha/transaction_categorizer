import pyautogui
import subprocess
import time
import os
from dotenv import load_dotenv

load_dotenv()

workbook_path = str(os.getenv("TABLEAU_WORKBOOK_PATH"))

def refresh_tableau():
    # Opens Tableau Desktop, loads the workbook, and refreshes all extracts.

    # Ensure the workbook path exists
    if not os.path.exists(workbook_path):
        raise FileNotFoundError(f"{workbook_path} not found")

    # 1. Open Tableau Desktop
    subprocess.run([
        "open",
        "-a", "/Applications/Tableau Desktop (Apple silicon) 2025.2.app",
        workbook_path
    ])
    time.sleep(20)  # wait for Tableau to fully open

    # 2. Open the workbook
    pyautogui.hotkey('command', 'o')
    time.sleep(2)
    pyautogui.typewrite(workbook_path)
    pyautogui.press('enter')

    time.sleep(10)  # wait for workbook to load

    # 3. Refresh data
    pyautogui.hotkey('command', 'shift', 'f')  # "Refresh All Extracts" shortcut
    time.sleep(10)

    print("✅ Tableau workbook refreshed successfully")

