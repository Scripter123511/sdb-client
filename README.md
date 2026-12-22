Credits: Vigo
# sdb-client

Python SDB-client voor Samsung Tizen TV's (poort `26101`).

## Installeren
```bash
pip install "git+https://github.com/Scripter123511/sdb-client.git"
```

## Gebruik
```bash
sdb-client <tv-ip> capability
```

Of vanuit Python:
```python
from sdb_client import run_command
print(run_command("<tv-ip>", "capability"))
```











the guy who gave me the idea:D
