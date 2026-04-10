#!/usr/bin/env bash
# gunicorn en mode eventlet pour supporter Socket.IO
# la variable PORT est fournie par l'environnement (Heroku, etc.)
gunicorn -k eventlet -w 1 -b 0.0.0.0:$PORT app:socketio
