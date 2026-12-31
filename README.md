# river-mud-memory

Which one warns about the other: the flow of a river, or its mud?

Transfer entropy on real daily data of the U.S. Geological Survey: river flow and suspended sediment of 3 rivers fed by snow, about 39,500 days between 1941 and 1984. The score is the share of what is still unknown about today that the other variable of yesterday explains.

Two traps are checked:

- **the season**: flow and mud both follow the season. The score is compared with the past of the same date in another year, which keeps the season and breaks the real link.
- **the own past**: the flow was perhaps already rising. The score is computed again when we also know if it was falling, steady or rising.

"Mud of yesterday warns about the flow of today":

| River | Season | Score | Knowing if the flow was already rising |
|---|---|---|---|
| Colorado near Cisco | snowmelt | 2.7 % (p 0.005) | -0.1 % (p 0.52) |
| | storms | 3.2 % (p 0.005) | **1.9 % (p 0.005)** |
| Green at Green River | snowmelt | 1.2 % (p 0.02) | -0.8 % (p 0.80) |
| | storms | 0.6 % (p 0.10) | 0.2 % (p 0.35) |
| San Juan at Mexican Hat | snowmelt | 0.3 % (p 0.29) | -1.3 % (p 0.97) |
| | storms | 4.5 % (p 0.005) | **2.3 % (p 0.005)** |

Snowmelt = April to June, storms = July to October.

- During snowmelt, mud seems to warn about flow. It is an illusion: when the river rises for weeks, the mud only says that the flow was already rising.
- During the storm season, on two rivers out of three, a small link stays. The mud of yesterday says something that the flow did not say yet.
- In the other direction, once the trend is known, nothing stays for flow warning about mud.
- An invented mud that only follows the flow of the same day warns about nothing (18 checks, smallest p 0.065).

## Run it

```
pip install numpy pytest
python mud.py
pytest
```

## Limits

- Daily averages. Storms last hours: most of the link inside a day cannot be seen here.
- A small score with 36 checks: the two bold results have the smallest p-value possible with 200 tries, but they deserve a check on other rivers.
- "Warns about" is not "causes". Rain, which drives both, is not in the data.
- Classes lose detail (5 for today, 15 for the own past, 3 for the trend).

Data: U.S. Geological Survey, National Water Information System, sites 09180500, 09315000 and 09379500, parameters 00060 and 80154. Public domain.
