# Databricks notebook source
import urllib.error
import urllib.request

SOURCES = {
    "control (pypi)": "https://pypi.org/simple/",
    "EU search API": "https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=SEDIA&text=traffic",
    "DFG calls": "https://www.dfg.de/de/foerderung/foerdermoeglichkeiten/ausschreibungen",
    "DFG RSS page": "https://www.dfg.de/de/service/rss",
    "BMFTR search": "https://www.bmftr.bund.de/SiteGlobals/Forms/Suche/Bekanntmachungsuche/Bekanntmachungsuche_Formular.html",
    "UNITAC": "https://unitac.un.org/en/open-call-2026",
}

for name, url in SOURCES.items():
    # The EU search API only accepts POST
    method = "POST" if name == "EU search API" else "GET"
    request = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            print(f"OK       {name}: {response.status}")
    except urllib.error.HTTPError as error:
        print(f"HTTP     {name}: {error.code}")
    except Exception as error:
        print(f"BLOCKED? {name}: {type(error).__name__}: {error}")
