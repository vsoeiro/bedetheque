"""
Unit tests for the SerieParser class.

Tests the parsing of series pages from bedetheque.com HTML.
"""

import pytest
from bedetheque.parsers.serie import SerieParser, ParsedSerieData
from bedetheque.models.serie import Serie
from tests.fixtures import (
    SERIE_HTML_MINIMAL,
    SERIE_HTML_WITH_ALBUMS,
)


class TestSerieParser:
    """Tests for SerieParser."""

    @pytest.fixture
    def parser(self):
        """Create a SerieParser instance."""
        return SerieParser()

    def test_parse_minimal_html(self, parser):
        """
        Test parsing a minimal series page with required fields.

        Given valid HTML with series ID and title,
        the parser should extract the basic fields correctly.
        """
        result = parser.parse(SERIE_HTML_MINIMAL)

        assert isinstance(result, ParsedSerieData)
        assert isinstance(result.serie, Serie)
        assert result.serie.identifiant == 1
        assert result.serie.titre == "Astérix"

    def test_extract_id_from_og_url(self, parser):
        """Test that series ID is correctly extracted from og:url meta tag."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.identifiant == 1

    def test_extract_titre(self, parser):
        """Test series title extraction from h1 element."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.titre == "Astérix"

    def test_extract_genre(self, parser):
        """Test genre field extraction from info list."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.genre == "Humour"

    def test_extract_origine(self, parser):
        """Test origine field extraction from info list."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.origine == "Europe"

    def test_extract_statut(self, parser):
        """Test publication status extraction."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.statut == "Série finie"

    def test_extract_tags(self, parser):
        """Test tag names extraction from page links."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert isinstance(result.tag_names, list)
        assert "Aventure" in result.tag_names
        assert "Humour" in result.tag_names

    def test_extract_resume(self, parser):
        """Test series summary/synopsis extraction."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.resume is not None
        assert "Gaulois" in result.serie.resume

    def test_extract_couverture(self, parser):
        """Test cover image URL extraction."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.couverture is not None
        assert "Asterix" in result.serie.couverture

    def test_extract_url(self, parser):
        """Test canonical URL extraction."""
        result = parser.parse(SERIE_HTML_MINIMAL)
        assert result.serie.url == "https://www.bedetheque.com/serie-1-BD-Asterix.html"

    def test_parse_with_albums(self, parser):
        """Test parsing series page that includes album blocks."""
        result = parser.parse(SERIE_HTML_WITH_ALBUMS)
        
        assert isinstance(result, ParsedSerieData)
        assert result.serie.identifiant == 39
        assert result.serie.titre == "Kookaburra"
        # Albums are parsed and included
        assert isinstance(result.albums, list)
