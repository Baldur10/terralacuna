"""One public-view check for adapters and the publisher."""
import json

_TOKENS = ("latitude", "longitude", "authorization", "password", "https://")
_ASSETS = (".tif", "href")


def assert_public(view):
    """Raise ValueError when serialized JSON contains a banned token.

    Contract records may still carry Source.url. This check is only for the
    browser payload. West, south, east and north numbers are not tokens.
    """
    blob = json.dumps(view, sort_keys=True).lower()
    for token in _TOKENS:
        if token in blob:
            raise ValueError("public_view_" + token)
    for token in _ASSETS:
        if token in blob:
            raise ValueError("public_view_asset")
