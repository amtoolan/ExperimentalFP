"""Start the oTree development server from PyCharm (same as typing `otree devserver`).

Open http://localhost:8000 in a browser once it is running.
"""
import os
import sys

from otree.main import execute_from_command_line

if __name__ == '__main__':
    # devserver launches a child `otree` process, so the venv's Scripts folder must be on PATH
    scripts_dir = os.path.dirname(sys.executable)
    os.environ['PATH'] = scripts_dir + os.pathsep + os.environ.get('PATH', '')
    # oTree holds a reference to the original sys.argv list, so modify it in place
    sys.argv[1:] = ['devserver']
    execute_from_command_line()
