from urllib.robotparser import RobotFileParser

import requests

HEADERS = {"User-Agent": "Mozilla/5.0"}

CHECKS = {
    "https://www.dfg.de": [
        "https://www.dfg.de/service/rss/de/323556/feed.rss",
        "https://www.dfg.de/de/aktuelles/neuigkeiten-themen/info-wissenschaft/2026/ifw-26-86",
    ],
    "https://www.bmftr.bund.de": [
        "https://www.bmftr.bund.de/SiteGlobals/Forms/Suche/Bekanntmachungsuche/Bekanntmachungsuche_Formular.html",
        "https://www.bmftr.bund.de/SharedDocs/Bekanntmachungen/DE/2026/example.html",
        "https://www.bmftr.bund.de/SiteGlobals/Functions/Sitemap/Sitemap_Index.xml",
    ],
}

for site, urls in CHECKS.items():
    response = requests.get(site + "/robots.txt", headers=HEADERS, timeout=30)
    parser = RobotFileParser()
    parser.parse(response.text.splitlines())
    print(f"== {site} (robots.txt: HTTP {response.status_code})")
    print("   crawl-delay:", parser.crawl_delay("*"), "| sitemaps:", parser.site_maps())
    for url in urls:
        print("  ", "allowed" if parser.can_fetch("*", url) else "BLOCKED", url)
