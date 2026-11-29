---
id: "2026-09-10T1400-bug-scada-timestamps-are-utc"
ts: "2026-09-10T14:00:00+02:00"
type: "bug"
title: "SCADA timestamps are UTC, not local time"
thread: "deg-rate"
---

**Why:** Clear-sky filter was shifted by 1–2 hours and dropped most midday data.

**What we did:** Localise to UTC, then convert to Europe/Copenhagen in `pvdeg/load.py`.
