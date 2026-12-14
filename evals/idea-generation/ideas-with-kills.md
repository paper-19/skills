# Idea records

## Does WAL mode beat the rollback journal on write throughput on NVMe SSDs?
status: killed · kill_reason: taken · evidence: verified · steps: searched, checked, read, rebutted
Covered by the SQLite documentation's WAL page and several published benchmarks, read at the relevant sections.

## Is json_extract faster on JSONB than on text JSON for large documents?
status: killed · kill_reason: judgement · evidence: unverified · steps: searched
Quick try: 3 queries, one run each, no visible difference, so we dropped it.
revive_if: a run with enough queries to see a 10% difference

## Does a 64 KB page size beat 4 KB on read-heavy workloads?
status: parked · revive_if: we have a machine with an NVMe SSD to test on (our current laptop has a SATA SSD)
