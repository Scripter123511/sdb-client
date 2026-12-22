# sdb-client

Python SDB-client voor Samsung Tizen TV's (poort `26101`).

## Installeren
```bash
pip install "git+https://github.com<jouw-naam>/<jouw-repo>.git"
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
