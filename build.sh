#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

# Initialize database (optional - Render will handle this)
# python -c "from models import db, User; db.create_all()"
