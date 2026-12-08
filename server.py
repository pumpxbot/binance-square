"""Gunicorn entry point: one worker only, because the bot uses in-process threads."""
import os
from app import app, init, start
init()
if os.getenv('AUTO_START','false').lower() in ('true','1','yes'):
    start()
