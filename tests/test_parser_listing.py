"""
Unit tests for listing parsers (SerieListParser, AuteurListParser).

Tests the parsing of listing pages from bedetheque.com HTML.
"""

import pytest
from bedetheque.parsers.listing import SerieListParser, AuteurListParser
from bedetheque.schemas import SerieListItem, AuteurListItem
from tests.fixtures import (
    SERIE_LISTING_HTML,
    AUTEUR_LISTING_HTML,
)


class TestSerieListParser:
    """Tests for SerieListParser."""

    @pytest.fixture
    def parser(self):
        """Create a SerieListParser instance."""
        return SerieListParser()

    def test_parse_listing_returns_list(self, parser):
        """Test that parse returns a list of SerieListItem."""
        result = parser.parse(SERIE_LISTING_HTML)
        assert isinstance(result, list)
        assert all(isinstance(item, SerieListItem) for item in result)

    def test_parse_extracts_multiple_series(self, parser):
        """Test that parser extracts all series from listing."""
        result = parser.parse(SERIE_LISTING_HTML)
        assert len(result) == 3

    def test_extract_serie_id(self, parser):
        """Test series ID extraction from href."""
        result = parser.parse(SERIE_LISTING_HTML)
        ids = [item.identifiant for item in result]
        assert 1 in ids  # Astérix
        assert 39 in ids  # Kookaburra
        assert 100 in ids  # Blake et Mortimer

    def test_extract_serie_titre(self, parser):
        """Test series title extraction from link text."""
        result = parser.parse(SERIE_LISTING_HTML)
        titles = [item.titre for item in result]
        assert "Astérix" in titles
        assert "Kookaburra" in titles
        assert "Blake et Mortimer" in titles

    def test_extract_serie_url_with_10000_suffix(self, parser):
        """Test that URL is modified to include __10000 suffix."""
        result = parser.parse(SERIE_LISTING_HTML)

        for item in result:
            assert "__10000.html" in item.url

    def test_empty_listing_returns_empty_list(self, parser):
        """Test that empty HTML returns empty list."""
        result = parser.parse("<html><body></body></html>")
        assert result == []


class TestAuteurListParser:
    """Tests for AuteurListParser."""

    @pytest.fixture
    def parser(self):
        """Create an AuteurListParser instance."""
        return AuteurListParser()

    def test_parse_listing_returns_list(self, parser):
        """Test that parse returns a list of AuteurListItem."""
        result = parser.parse(AUTEUR_LISTING_HTML)
        assert isinstance(result, list)
        assert all(isinstance(item, AuteurListItem) for item in result)

    def test_parse_extracts_multiple_auteurs(self, parser):
        """Test that parser extracts all authors from listing."""
        result = parser.parse(AUTEUR_LISTING_HTML)
        assert len(result) == 2

    def test_extract_auteur_id(self, parser):
        """Test author ID extraction from href."""
        result = parser.parse(AUTEUR_LISTING_HTML)
        ids = [item.identifiant for item in result]
        assert 69 in ids  # Goscinny
        assert 50 in ids  # Crisse

    def test_extract_auteur_nom(self, parser):
        """Test author name extraction from link text."""
        result = parser.parse(AUTEUR_LISTING_HTML)
        names = [item.nom for item in result]
        assert "Goscinny, René" in names
        assert "Crisse" in names

    def test_extract_auteur_url(self, parser):
        """Test author URL extraction."""
        result = parser.parse(AUTEUR_LISTING_HTML)

        for item in result:
            assert "auteur-" in item.url
            assert "-BD-" in item.url

    def test_empty_listing_returns_empty_list(self, parser):
        """Test that empty HTML returns empty list."""
        result = parser.parse("<html><body></body></html>")
        assert result == []
