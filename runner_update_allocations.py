'''
Fetches new 13F filings for every fund. Runs daily on GitHub (.github/workflows/daily_fetch.yml).
'''
import json
import os
import sys
from datetime import datetime, timedelta, timezone

from fetch_hedge_fund_allocations import (generate_investment_allocations, load_top_funds,
                                          publish_latest_allocations)
from filing_values import repair_values

META_PATH = './sec/allocations_meta.json'
# This many failures in a row mean the SEC is unreachable or blocking us, so asking on only makes it worse.
GIVE_UP_AFTER = 10
# Now and then the SEC's server fails for a moment. The next run makes up for it, so it is no reason for an alarm.
ALARM_AFTER = timedelta(days=3)


def load_allocations_meta():
    if os.path.exists(META_PATH):
        with open(META_PATH, 'r') as f:
            return json.load(f)
    return {}


def save_allocations_meta(data):
    os.makedirs(os.path.dirname(META_PATH), exist_ok=True)
    with open(META_PATH, 'w') as f:
        json.dump(data, f, indent=4)


def update_all():
    '''Returns the funds that keep failing. One broken filing must not stop the other funds.'''
    meta = load_allocations_meta()
    now = datetime.now(timezone.utc)
    today, overdue = f'{now:%Y-%m-%d}', f'{now - ALARM_AFTER:%Y-%m-%d}'

    failed, in_a_row, new_reports = [], 0, set()
    for cik, info in load_top_funds().items():
        try:
            last_check = meta.get(cik, {}).get('technical_update_date', '')
            latest_report, new = generate_investment_allocations(cik, last_check)
        except Exception as e:
            print(f"{info['name']} ({cik}) failed: {type(e).__name__}: {e}")
            failed.append(cik)
            in_a_row += 1
            if in_a_row == GIVE_UP_AFTER:
                print(f'{in_a_row} funds in a row failed, giving up for today')
                break
            continue
        in_a_row = 0
        new_reports.update(new)
        entry = meta.setdefault(cik, {})
        entry['technical_update_date'] = today
        if latest_report and entry.get('practical_update_date') != latest_report:
            entry['practical_update_date'] = latest_report
            print(f"{info['name']}: new holdings as of {latest_report}")
    save_allocations_meta(meta)
    # Last, because only the filings of the other funds show which values cannot be right.
    for cik in repair_values(new_reports):
        publish_latest_allocations(cik)
    if in_a_row == GIVE_UP_AFTER:
        return failed
    return [cik for cik in failed if meta.get(cik, {}).get('technical_update_date', '') < overdue]


if __name__ == '__main__':
    failed = update_all()
    if failed:
        sys.exit(f"{len(failed)} funds could not be updated: {', '.join(failed)}")
