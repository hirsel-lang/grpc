"""The grpc authority law: exact reached kinds for every export of the packed package.

The wire rules (module wire) and the status types reach nothing. A client reaches Net, Clock
and Tasks. Only serve, which holds the server identities, reaches Secret (DESIGN §6.5).
"""

import json
import sys

expected = {
    "grpc/channel": {"Net", "Clock", "Tasks"},
    "grpc/close": {"Tasks"},
    "grpc/open": {"Clock"},
    "grpc/server_stream": {"Clock"},
    "grpc/unary": {"Clock"},
    "grpc/serve": {"Net", "Clock", "Tasks", "Secret"},
    "grpc/serve_connection": {"Net", "Clock", "Tasks"},
}

with open(sys.argv[1], encoding="utf-8") as source:
    packages = {package["id"]: package for package in json.load(source)["result"]["packages"]}

package = packages["hirsel.ai/grpc@1"]
card = package["card"]
reached = card["reached"]
if not expected.keys() <= reached.keys():
    raise SystemExit(f"exports missing from the card: {sorted(expected.keys() - reached.keys())}")
if not any(name.startswith("wire/") for name in reached):
    raise SystemExit("no wire exports were reached")

for name, observed in reached.items():
    kinds = expected.get(name, set())
    if set(observed["kinds"]) != kinds or observed["unresolved"] is not None:
        raise SystemExit(f"{name}: expected {sorted(kinds)}, observed {observed}")
    if observed["contained"] or observed["provided"]:
        raise SystemExit(f"{name}: unexpected contained or provided authority: {observed}")

carried_wire = sorted(name for name in card["carried"] if name.startswith("wire/"))
if carried_wire:
    raise SystemExit(f"wire exports carry authority: {carried_wire}")

allowed = set().union(*expected.values())
if set(card["verdict"]) != allowed:
    raise SystemExit(f"unexpected package verdict: {card['verdict']}")
binding, = package["bindings"]
if set(binding["authority"]) != allowed:
    raise SystemExit(f"consumer authority differs from the package verdict: {binding}")
