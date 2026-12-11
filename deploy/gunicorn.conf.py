import os

bind = "unix:/run/gj/gunicorn.sock"
workers = int(os.environ.get("GUNICORN_WORKERS", "2"))
worker_class = "sync"
timeout = int(os.environ.get("GUNICORN_TIMEOUT", "30"))
graceful_timeout = int(os.environ.get("GUNICORN_GRACEFUL_TIMEOUT", "30"))
umask = 0o007
accesslog = None
errorlog = "-"
capture_output = False
# Nginx sanitizes the sole trusted forwarding header over the private socket.
forwarded_allow_ips = ""
