import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import utils.role_access as ra

print("Role nav items keys:", list(ra.ROLE_NAV_ITEMS.keys()))
for role, items in ra.ROLE_NAV_ITEMS.items():
    labels = [it.get("label") for it in items]
    print(f"[{role}]: {len(labels)} items -> {labels}")
