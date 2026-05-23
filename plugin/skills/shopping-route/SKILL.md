---
name: shopping-route
description: Berechnet eine Geo-Shopping-Route ueber OSM/Overpass. Triggert bei "einkaufsroute", "wo kaufe ich", "geo shopping", "baumarkt route", "wo gibts".
type: skill
triggers:
  - "einkaufsroute"
  - "wo kaufe ich"
  - "geo shopping"
  - "baumarkt route"
  - "shopping liste"
  - "wo gibts"
  - "wo bekomme ich"
---

# Shopping-Route

## Wann ausloesen
Wenn Mohammad wissen will, wo er ein bestimmtes Material/Produkt kaufen kann oder eine optimale Route durch mehrere Baumaerkte braucht.

## Was tun
1. Wenn ein konkreter Query in der Anfrage steht ("Schrauben M6", "Holzschutz-Lasur"), als `--query "..."` durchreichen.
2. Sonst: `baraka shop` ohne Query - die BARAKA-Logik leitet Bedarf aus offenen T-NNN BOM-Daten ab.
3. Hinweis an User: Datenquelle ist **OSM Overpass** (kostenlos, ratenbegrenzt - bei vielen Abfragen kann es einen Moment dauern).
4. CLI-Output (Liste von Baeumaerkten mit Distanzen, Route) durchreichen.

## Beispiel
User: "Wo kaufe ich Holzschutz-Lasur in Dortmund?"

Skill -> `baraka shop --query "Holzschutz-Lasur"` -> Liste der naechstgelegenen Baumaerkte mit Distanz und Fahrzeit.
