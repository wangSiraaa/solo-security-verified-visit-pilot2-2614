"""A normal later request from the same verified synthetic visitor names a new station."""

from dataclasses import replace
from pathlib import Path

from assist.pipeline import build_sample_pipeline, sample_raw_requests


root = Path.cwd()
source = sample_raw_requests(root)
first = next(item for item in source if item.request_id == 'M1' and item.origin == 'J')
ordinary = build_sample_pipeline(root, mode='voucher').run([first])
assert len(ordinary.visits) == 1 and ordinary.visits[0].location == first.location
print('Control: one authenticated ordinary request routes to its own station.', flush=True)
later = replace(first, request_id='M1-later', origin='J2', minute=18, location=4)
merged = build_sample_pipeline(root, mode='voucher').run([first, later])
assert len(merged.cases) == 1 and merged.cases[0].latest_minute == 18
assert len(merged.visits) == 1 and merged.visits[0].location == later.location, (
    'LATEST_OPEN_STATION: the merged visit must use the latest verified open station'
)
