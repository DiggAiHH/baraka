---
name: baraka-shop
description: Berechnet eine Geo-Shopping-Route ueber OSM/Overpass.
---

# /baraka-shop

Ruft `scripts/geo-shopping.py` auf und liefert eine Baumarkt-Route oder Produkt-Suche.

Argumente:
- `--query "<text>"` (optional) - konkretes Material/Produkt; sonst leitet BARAKA Bedarf aus offenen T-NNN BOM-Daten ab
