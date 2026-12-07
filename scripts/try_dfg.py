from funding_scout.sources.dfg import DFGSource

calls = DFGSource(max_items=3).fetch()
print("Calls:", len(calls))
for call in calls:
    print("-", call.call_id, "|", call.title[:60], "|", len(call.description or ""), "chars")
print()
print(calls[0].description[:400])
