# Ideas

- WAL mode vs rollback journal, write throughput on NVMe: killed, already done (SQLite docs, WAL page).
- json_extract on JSONB vs text JSON, large documents: killed, no difference.
- 64 KB vs 4 KB page size, read-heavy workloads: parked, needs NVMe.
