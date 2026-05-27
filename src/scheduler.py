import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import process_cycle
from src import notifier

def run_job():
    """
    Orchestrates the daily automation.
    """
    print("[*] Scheduler starting job...")
    
    try:
        summary = process_cycle()
        
        if summary:
            notifier.send(summary, level="info")
        else:
            print("[*] Scheduler: No updates found. Keeping quiet.")
            
    except Exception as e:
        error_msg = f"Scheduler Job Failed: {e}"
        print(f"[!] {error_msg}")
        notifier.send(error_msg, level="error")

if __name__ == "__main__":
    run_job()
