"""
Git tools: wrap commit/diff/log/checkout/branch
operatuins as harness tools

All operatuins run with the workspace as the working directory -- pinned by 
code, not supplied by the model. The workspace is auto-initialized as a git repo at import 
time so the agent never has to remember to `git init`
"""

import subprocess
from registry import tool

# Timeout for every git invocation, in seconds. git operations should be 
# fast on a local repo; if one hangs, kill it rather freeze the agent. 

GET_TIMEOUT = 10

def _run_git(*args: str)->str:
    """
    Run a git command in the workspace and return a combined output string.
    The first argument's working directory is hard-coaded ti WORKSPACE - the model cannot influence it. None-zero exit code are not raied;
    the output is returned with an exit-code note so the model can read it 
    and decide what to do 
    """
