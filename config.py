import os
from dotenv import load_dotenv
load_dotenv()

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
CODEBASE_DIR = os.path.join(os.path.dirname(__file__), "benchmark", "codebase")
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
N_BUGS = 10  # run all 10 bugs
