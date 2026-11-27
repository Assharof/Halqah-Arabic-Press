"""Prepare the hosted database before Vercel publishes the site."""

import os
import subprocess
import sys


def main():
    if not (os.environ.get("DATABASE_URL") or os.environ.get("DATABASE_POSTGRES_URL_NON_POOLING")):
        return
    subprocess.check_call([sys.executable, "manage.py", "migrate", "--noinput"])
    subprocess.check_call([sys.executable, "manage.py", "load_initial_content"])


if __name__ == "__main__":
    main()
