"""Smallest text adapter example. This intentionally ignores every contribution."""
import json
import sys

for line in sys.stdin:
    operation = json.loads(line)
    response = {"id": operation["id"]}
    if operation["op"] == "query":
        response["text"] = "I don't know."
    else:
        response["ready"] = True
    print(json.dumps(response), flush=True)
