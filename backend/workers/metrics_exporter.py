from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST

WORKER_RUNNING = Gauge('worker_running', 'Number of running workers')
QUEUE_SIZE = Gauge('queue_size', 'Number of tasks in queue')
GPU_USAGE = Gauge('gpu_usage', 'GPU usage percentage')
RETRY_TOTAL = Counter('retry_total', 'Total number of retries')

def get_metrics():
    return generate_latest(), CONTENT_TYPE_LATEST