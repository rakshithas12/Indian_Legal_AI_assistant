#!/usr/bin/env python3
"""
Load environment variables from .env file for Windows compatibility
"""

import os

def load_env_file(env_file_path='.env'):
    """Load environment variables from .env file"""
    if os.path.exists(env_file_path):
        with open(env_file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    # Strip quotes and whitespace
                    value = value.strip().strip('"').strip("'")
                    os.environ[key] = value
        print(f"✅ Loaded environment variables from {env_file_path}")
    else:
        print(f"⚠️ {env_file_path} file not found")

if __name__ == "__main__":
    load_env_file()
