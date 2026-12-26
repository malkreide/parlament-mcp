# Herkunft der Fehlerseiten

Eigener Ordner, weil `scripts/record_fixtures.py` in `tests/fixtures/` jede
Datei entfernt, die es nicht selbst geschrieben hat. Diese Seite liess sich nur
waehrend der Schliessung aufzeichnen.

## `schliessung_403.html`

- **Aufgezeichnet:** 2026-12-26, per `curl`
- **Anfrage:** `https://ws.parlament.ch/odata.svc/Session?$format=json&$top=1`
- **Antwort:** HTTP 403, `Content-Type: text/html` (ohne `charset`)
- **Auswahl:** ungekuerzt, byte-genau
- **Groesse:** 1716 Bytes
- **SHA-256:** `191097754b3f7dcfa1aaf45b026840e5b156d9f04de3406889f34e9fcff84242`
