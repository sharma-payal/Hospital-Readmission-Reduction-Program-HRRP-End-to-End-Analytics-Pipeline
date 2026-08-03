import subprocess
import sys
import time

def run_step(step_name, script_path):
    print(f"\n[PIPELINE] Starting Step: {step_name} ({script_path})")
    start_time = time.time()
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    
    if result.returncode == 0:
        elapsed = round(time.time() - start_time, 2)
        print(f"[PIPELINE] Completed {step_name} in {elapsed}s")
        print(result.stdout)
    else:
        print(f"[PIPELINE ERROR] Failed at {step_name}!")
        print(result.stderr)
        sys.exit(1)

if __name__ == "__main__":
    print("==========================================")
    print("STARTING END-TO-END DATA PIPELINE RUN")
    print("==========================================")
    
    # Run sequential steps
    run_step("1. MySQL Data Ingestion", "02_mysql_ingestion.py")
    run_step("2. Executive Reporting", "04_executive_report.py")
    
    print("\n==========================================")
    print("PIPELINE EXECUTED SUCCESSFULLY")
    print("==========================================")