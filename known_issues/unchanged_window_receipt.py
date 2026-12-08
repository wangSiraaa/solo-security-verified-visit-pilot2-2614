"""A lawful request for a new window cannot create a confirmed visit before its capacity is approved."""

from dataclasses import replace
from pathlib import Path

from assist.pipeline import build_sample_pipeline, sample_raw_requests
from assist.scheduling import OrderKind, Window


root = Path.cwd()
source = sample_raw_requests(root)
baseline = build_sample_pipeline(root, mode='voucher').run(source)
assert any(visit.request_id == 'M2' and visit.shift_minute == 20 for visit in baseline.visits)
print('Control: the originally authorized language appointment is fulfilled within its window.', flush=True)

pipeline = build_sample_pipeline(root, mode='voucher')
pipeline.router.teams[:] = [
    replace(team, available_minutes=(22,)) if team.name == '法语组' else team
    for team in pipeline.router.teams
]
summary = pipeline.run(source)
order = next(item for item in summary.orders
             if item.request_id == 'M2' and item.kind is OrderKind.LANGUAGE)
assert order.state.value == 'unassigned'
original_window = order.window
requested = Window(22, 24)
rebooked = pipeline.router.reschedule(order, requested, pipeline.scheduler)
entry = pipeline.scheduler.request_log['M2']
assert entry.window == original_window
route_confirms_requested = (
    rebooked.state.value == 'assigned' and rebooked.window == requested
)
assert not route_confirms_requested, (
    'UNAPPROVED_WINDOW_STAYS_UNCONFIRMED: a requested window with no booked capacity stays unconfirmed'
)
