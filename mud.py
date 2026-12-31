"""Which one warns about the other: the flow of a river, or its mud?

Transfer entropy on real daily data (USGS, 3 rivers fed by snow, 33 to 38 years of days):
how much of what is still unknown about today does the other variable of yesterday explain?

Two traps are checked:
season     both follow the season. The score is compared with the past of the same date in
           another year, which keeps the season and breaks the real link.
own past   the variable itself was perhaps already rising. The score is computed again when
           we also know if it was falling, steady or rising.

A control replaces the mud by an invented mud that only follows the flow of the same day,
with the same noise: it must not warn about anything.
"""
import csv
import datetime as dt
from pathlib import Path

import numpy as np

RIVERS = {'09180500': 'Colorado near Cisco', '09315000': 'Green at Green River', '09379500': 'San Juan at Mexican Hat'}
SEASONS = {'snowmelt (Apr-Jun)': (4, 5, 6), 'storms (Jul-Oct)': (7, 8, 9, 10), 'winter (Nov-Mar)': (11, 12, 1, 2, 3)}


def load(site, folder=Path(__file__).parent / 'data'):
    """Year x day tables, log scale, missing days = nan."""
    rows = list(csv.DictReader(open(folder / (site + '.csv'))))
    first = int(rows[0]['date'][:4])
    n = int(rows[-1]['date'][:4]) - first + 1
    flow, mud = np.full((n, 366), np.nan), np.full((n, 366), np.nan)
    for r in rows:
        d = dt.date.fromisoformat(r['date'])
        k = (dt.date(2000, d.month, d.day) - dt.date(2000, 1, 1)).days
        flow[d.year - first, k], mud[d.year - first, k] = np.log(float(r['flow_cfs'])), np.log(float(r['mud_mg_l']))
    return flow, mud


def classes(x, k):
    """k classes of equal size."""
    return np.argsort(np.argsort(x, kind='stable'), kind='stable') * k // len(x)


def entropy(*cols):
    code = np.zeros(len(cols[0]), int)
    for c in cols:
        code = code * 50 + c
    p = np.unique(code, return_counts=True)[1] / len(code)
    return -np.sum(p * np.log2(p))


def other_year(years, r):
    while True:
        p = r.permutation(years)
        if (p != years).all():
            return p


def link(cause, effect, months, trend=False, tries=200, seed=0):
    """Share (%) of the unknown part of the effect explained by the cause of the day before,
    above the same date of another year, and its p-value."""
    k = np.array([i for i in range(2, 366) if (dt.date(2000, 1, 1) + dt.timedelta(i)).month in months])
    new, own, before, other = effect[:, k], effect[:, k - 1], effect[:, k - 2], cause[:, k - 1]
    r = np.random.default_rng(seed)

    def share(o):
        ok = ~(np.isnan(new) | np.isnan(own) | np.isnan(before) | np.isnan(o))
        a, b = classes(new[ok], 5), classes(o[ok], 5)
        c = (classes(own[ok], 15),) + ((classes((own - before)[ok], 3),) if trend else ())
        unknown = entropy(a, *c) - entropy(*c)
        return 100 * (unknown - entropy(a, b, *c) + entropy(b, *c)) / unknown

    raw = share(other)
    good = np.where((~np.isnan(other)).mean(1) > 0.5)[0]
    fake = []
    for _ in range(tries):
        o = np.full_like(other, np.nan)
        o[good] = other[other_year(good, r)]
        fake.append(share(o))
    return raw - np.mean(fake), (1 + np.sum(np.array(fake) >= raw)) / (tries + 1)


def invented_mud(flow, mud, seed=1):
    ok = ~(np.isnan(flow) | np.isnan(mud))
    b, a = np.polyfit(flow[ok], mud[ok], 1)
    noise = (mud - a - b * flow)[ok].std()
    out = a + b * flow + noise * np.random.default_rng(seed).normal(size=flow.shape)
    out[~ok] = np.nan
    return out


if __name__ == '__main__':
    for site, name in RIVERS.items():
        flow, mud = load(site)
        print('\n%s, %d days' % (name, (~np.isnan(mud)).sum()))
        for season, months in SEASONS.items():
            for label, a, b in (('flow warns about mud', flow, mud), ('mud warns about flow', mud, flow),
                                ('control', invented_mud(flow, mud), flow)):
                print('  %-19s %-21s %5.1f %%  p %.3f    knowing the trend %5.1f %%  p %.3f' % (
                    season, label, *link(a, b, months), *link(a, b, months, trend=True)), flush=True)
