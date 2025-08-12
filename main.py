import os
import sys
import subprocess

def run_streamlit_app():
    try:
        # Check if running as executable or script
        if getattr(sys, 'frozen', False):
            # Running as executable
            script_dir = os.path.dirname(sys.executable)
        else:
            # Running as script
            script_dir = os.path.dirname(os.path.abspath(__file__))

        app_path = os.path.join(script_dir, "app.py")

        # Start the Streamlit app
        subprocess.run(["streamlit", "run", app_path], check=True)
    except Exception as e:
        print(f"Error running Streamlit app: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    run_streamlit_app()


