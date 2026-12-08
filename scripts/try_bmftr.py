from funding_scout.sources.bmftr import BMFTRSource

calls = BMFTRSource(max_items=2).fetch()
print("Calls:", len(calls))
for call in calls:
    print("-", call.call_id, "|", call.deadline, "|", len(call.description or ""), "chars")
    print("  title:", call.title[:150])
print()
print(calls[0].description[:500])
