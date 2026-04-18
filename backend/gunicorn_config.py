import multiprocessing
import os

# Server socket
bind = "0.0.0.0:5000"
backlog = 2048

# Worker processes
# For c7i.flex large (2 vCPU): Optimized for I/O-bound transaction processing
# gevent allows each worker to handle thousands of concurrent connections
workers = 4  # 4 workers (2 per CPU core) - optimal for gevent async I/O
worker_class = "gevent"  # Use gevent for async I/O (handles concurrent requests efficiently)
worker_connections = 2000  # Each worker handles 2000 concurrent connections = 8000 total
max_requests = 5000  # Restart workers after 5000 requests (prevent memory leaks)
max_requests_jitter = 200
timeout = 180  # 180 seconds for slow payment gateway APIs
keepalive = 15  # Keep connections alive longer for better reuse
graceful_timeout = 60  # Graceful shutdown timeout

# Logging
log_dir = "/var/log/moneyone"
os.makedirs(log_dir, exist_ok=True)
accesslog = "-"  # Log to stdout (terminal)
errorlog = "-"   # Log to stderr (terminal)
loglevel = "debug"  # Changed from "info" to "debug" for more detailed logs
# Detailed access log format with IP, method, path, status, response time
access_log_format = '%(t)s | IP: %(h)s | %(m)s %(U)s%(q)s | Status: %(s)s | Size: %(B)s | Time: %(M)sms | Referrer: "%(f)s" | User-Agent: "%(a)s"'

# Server mechanics
daemon = False
pidfile = "/var/run/moneyone-api.pid"
umask = 0
user = None
group = None
tmp_upload_dir = None

# Performance
preload_app = True  # Load app before forking workers (saves memory)

# Server hooks
def on_starting(server):
    """Called just before the master process is initialized."""
    print(f"Starting Gunicorn with {workers} workers")

def on_reload(server):
    """Called to recycle workers during a reload via SIGHUP."""
    print("Reloading Gunicorn workers")

def when_ready(server):
    """Called just after the server is started."""
    print(f"Gunicorn is ready. Listening on {bind}")

def worker_int(worker):
    """Called just after a worker exited on SIGINT or SIGQUIT."""
    print(f"Worker {worker.pid} received INT or QUIT signal")

def worker_abort(worker):
    """Called when a worker received the SIGABRT signal."""
    print(f"Worker {worker.pid} received SIGABRT signal")
