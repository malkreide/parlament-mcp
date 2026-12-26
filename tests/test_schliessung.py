"""Die Jahreswechsel-Schliessung der Quelle wird als solche gemeldet (Issue 86).

Die Seite ist aufgezeichnet, nicht nachgebaut; Herkunft in
`tests/fixtures_fehlerseiten/PROVENANCE.md`.
"""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest
import respx
from mcp.server.mcpserver.exceptions import ToolError

from parlament_mcp.server import mcp

SEITE = (
    Path(__file__).resolve().parent / "fixtures_fehlerseiten" / "schliessung_403.html"
).read_bytes()


async def _meldung(tool: str, args: dict, status: int, body: bytes) -> tuple[str, int]:
    """Werkzeug gegen eine feste Antwort rufen: Fehlermeldung und Zahl der Anfragen."""
    antwort = httpx.Response(status, content=body, headers={"Content-Type": "text/html"})
    with respx.mock:
        route = respx.get(url__startswith="https://ws.parlament.ch/").mock(return_value=antwort)
        with pytest.raises(ToolError) as exc:
            await mcp.call_tool(tool, args)
    return str(exc.value), route.call_count


# Je ein Werkzeug pro Abrufweg: `server._odata_get` und `transcripts._fetch`.
@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("parlament_get_sessions", {"params": {}}),
        ("parlament_search_transcripts", {"params": {"keyword": "Klima"}}),
    ],
)
async def test_schliessung_wird_benannt(tool, args):
    text, anfragen = await _meldung(tool, args, 403, SEITE)
    assert "vorübergehend geschlossen" in text
    assert "wieder erreichbar: 2027." in text
    assert "HTTP 403" in text
    assert anfragen == 1


async def test_jahr_kommt_aus_der_seite():
    text, _ = await _meldung(
        "parlament_get_sessions", {"params": {}}, 403, SEITE.replace(b"2027", b"2031")
    )
    assert "wieder erreichbar: 2031." in text


async def test_ohne_jahr_wird_keines_behauptet():
    seite = SEITE.replace(b"im 2027 wieder erreichbar", b"bald wieder erreichbar")
    text, _ = await _meldung("parlament_get_sessions", {"params": {}}, 403, seite)
    assert "vorübergehend geschlossen" in text
    assert "Hinweisseite" not in text


async def test_fremder_text_geht_nicht_in_die_meldung():
    seite = SEITE.replace(b"im 2027 wieder", b"FREMD im 2027 wieder")
    text, _ = await _meldung("parlament_get_sessions", {"params": {}}, 403, seite)
    assert "2027" in text
    assert "FREMD" not in text


@pytest.mark.parametrize(
    ("status", "body", "erwartet"),
    [
        (403, b"<html><h1>Access Denied</h1></html>", "API-Anfrage fehlgeschlagen (HTTP 403)"),
        (404, SEITE, "Ressource nicht gefunden"),
    ],
)
async def test_andere_fehler_bleiben_wie_bisher(status, body, erwartet):
    text, _ = await _meldung("parlament_get_sessions", {"params": {}}, status, body)
    assert erwartet in text
    assert "geschlossen" not in text
