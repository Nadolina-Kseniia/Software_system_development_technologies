"""Prometheus metrics."""

from prometheus_client import Counter, Gauge, Histogram, start_http_server

# Requirements NFR-01
LATENCY_BUCKETS = (0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.5, 5.0)

http_requests_total = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "path", "status"]
)
http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "path", "outcome"],
    buckets=LATENCY_BUCKETS,
)
db_pool_in_use = Gauge("db_pool_in_use", "DB pool connections in use")
broker_dlq_messages = Gauge("broker_dlq_messages", "Messages in DLQ", ["queue"])
bookings_created_total = Counter("bookings_created_total", "Bookings created", ["seat_kind"])
bookings_rejected_total = Counter("bookings_rejected_total", "Bookings rejected", ["reason"])


def start_metrics_server(port: int) -> None:
    start_http_server(port)
