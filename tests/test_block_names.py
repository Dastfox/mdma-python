"""Block name grammar: letters, digits, hyphens and underscores."""

import pytest

from mdma import render
from mdma.errors import MdmaSyntaxError


def test_accepts_underscores():
    src = "@inputs\n<sales_channel_id>\nthe channel\n<carrier_name>\nthe carrier\n"
    result = render(src, {})
    assert result["sales_channel_id"] == "the channel"
    assert result["carrier_name"] == "the carrier"


def test_accepts_a_leading_underscore():
    assert render("@inputs\n<_private>\nhidden\n", {})["_private"] == "hidden"


def test_accepts_underscores_in_a_multi_line_header():
    src = (
        "@inputs\nreleases: object[] = []\n"
        "<release_entry\nmultiple: entry in releases\n>\n{{ entry.version }}\n"
    )
    result = render(src, {"releases": [{"version": "1.0"}, {"version": "2.0"}]})
    assert result["release_entry"] == ["1.0", "2.0"]


def test_accepts_underscores_in_a_bare_name_line():
    src = (
        "@inputs\nreleases: object[] = []\n"
        "<\nrelease_entry\nmultiple: entry in releases\n>\n{{ entry.version }}\n"
    )
    assert render(src, {"releases": [{"version": "1.0"}]})["release_entry"] == ["1.0"]


def test_references_an_underscored_block_from_a_later_block():
    # A hyphenated name cannot be referenced this way ("a - b" is a subtraction),
    # which is what underscores buy beyond being a valid name.
    src = "@inputs\n<stock_query>\nexport_web\n<out>\nquery: {{ stock_query }}\n"
    assert render(src, {})["out"] == "query: export_web"


def test_still_accepts_hyphens_and_rejects_other_punctuation():
    assert render("@inputs\n<release-notes>\nnotes\n", {})["release-notes"] == "notes"
    # A line that is not a valid header is body text, so this file has no block at all.
    with pytest.raises(MdmaSyntaxError):
        render("@inputs\n<not a header>\nbody\n", {})
