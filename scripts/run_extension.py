"""Run one sealed runner invocation and keep a gzip receipt of it in results/receipts/<run>.json.gz."""
import os
import sys

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "src", "runner.py")

if __name__ == "__main__":
    args = sys.argv[1:]
    os.makedirs(os.path.join(PKG, "results", "receipts"), exist_ok=True)
    receipt = integrity.run_with_receipt(
        [PY, RUNNER, *args], os.path.join(PKG, "results", "receipts", f"{args[0]}.json.gz"),
        cwd=PKG, timeout=3600, inputs=[RUNNER, os.path.join(PKG, "src", "tvscore.py")])
    sys.stdout.write(receipt["stdout"])
    sys.stderr.write(receipt["stderr"])
    print(f"returncode={receipt['returncode']} seconds={receipt['seconds']} timed_out={receipt['timed_out']}")
    sys.exit(receipt["returncode"] if receipt["returncode"] is not None else 124)
