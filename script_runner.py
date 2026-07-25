import subprocess
import signal
import sys

def run_scripts():
    # Start both scripts+
    p1 = subprocess.Popen(['python', 'tray_standalone.py'])
    p2 = subprocess.Popen(['python', 'main.py'])

    def terminate_all():
        if p1.poll() is None:
            p1.terminate()
        if p2.poll() is None:
            p2.terminate()
        try:
            p1.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p1.kill()
        try:
            p2.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p2.kill()

    # Handle Ctrl+C or other termination signals
    def signal_handler(sig, frame):
        print("Termination signal received. Cleaning up...")
        terminate_all()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        p1.wait()  # Wait until p1 exits
    finally:
        # Once p1 is done (or exception occurs), terminate p2
        terminate_all()

if __name__ == "__main__":
    run_scripts()
