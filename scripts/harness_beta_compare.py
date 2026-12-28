"""research/harness/bw_beta.py from the experiment workflow, which holds both Betwatch keys: how closely the two feeds agree, counts only."""
import runpy, subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pandas"], check=True)
sys.argv[0] = "research/harness/bw_beta.py"; runpy.run_path(sys.argv[0], run_name="__main__")
