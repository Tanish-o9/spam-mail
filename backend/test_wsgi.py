import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("[Test] Attempting import of luxury_core.wsgi...")
    import luxury_core.wsgi
    print("[Test] Success! Imported luxury_core.wsgi.")
except Exception as e:
    import traceback
    print("[Test] Failed with Exception:")
    traceback.print_exc()
