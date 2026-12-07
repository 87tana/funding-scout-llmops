from funding_scout.sources.eu import EUSource

calls = EUSource(search_terms=["road traffic"]).fetch()
print("Calls:", len(calls))
print(calls[0].call_id, "|", calls[0].title, "|", calls[0].deadline, "|", calls[0].status)
print("Description length:", len(calls[0].description or ""))
