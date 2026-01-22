"""
Unit tests for the AlbumParser class.

Tests the parsing of album blocks from bedetheque.com HTML.
"""

import pytest
from bs4 import BeautifulSoup
from bedetheque.parsers.album import AlbumParser
from bedetheque.schemas import AlbumSchema
from tests.fixtures import (
    ALBUM_ELEMENT_HTML,
    ALBUM_HS_HTML,
    ALBUM_INTEGRAL_HTML,
    ALBUM_MULTIPLE_AUTHORS_HTML,
)


class TestAlbumParser:
    """Tests for AlbumParser."""

    @pytest.fixture
    def parser(self):
        """Create an AlbumParser instance."""
        return AlbumParser()

    def _get_element(self, html: str):
        """Parse HTML and return the li element."""
        soup = BeautifulSoup(html, "lxml")
        return soup.find("li")

    def test_parse_element_basic(self, parser):
        """
        Test parsing a basic album element.

        Given a valid album HTML block, the parser should extract
        ID, title, number, and cover image.
        """
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 39)

        assert isinstance(result, AlbumSchema)
        assert result.identifiant == 100
        assert result.titre == "Planète Dakoï"
        assert result.numero == "1"
        assert result.identifiant_serie == 39

    def test_extract_id(self, parser):
        """Test album ID extraction from element id attribute."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert result.identifiant == 100

    def test_extract_titre_numero(self, parser):
        """Test title and number extraction."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert result.titre == "Planète Dakoï"
        assert result.numero == "1"

    def test_extract_hs_numero(self, parser):
        """Test Hors-Série (HS) number extraction."""
        element = self._get_element(ALBUM_HS_HTML)
        result = parser.parse_element(element, 1)
        assert result.numero == "HS1"

    def test_extract_integral_numero(self, parser):
        """Test integral album number extraction (INT format)."""
        element = self._get_element(ALBUM_INTEGRAL_HTML)
        result = parser.parse_element(element, 1)
        assert result.numero == "INT01"

    def test_extract_depot_legal(self, parser):
        """Test depot legal date extraction and MM/YYYY cleanup."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert result.depot_legal == "05/1997"

    def test_extract_depot_legal_with_parution(self, parser):
        """Test depot legal cleanup when format includes parution date."""
        element = self._get_element(ALBUM_HS_HTML)
        result = parser.parse_element(element, 1)
        assert "10/2017" in str(result.depot_legal)

    def test_extract_authors_single(self, parser):
        """Test single author extraction per role."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert "scenario" in result.auteurs_by_role

    def test_extract_authors_multiple(self, parser):
        """Test multiple authors extraction for same role."""
        element = self._get_element(ALBUM_MULTIPLE_AUTHORS_HTML)
        result = parser.parse_element(element, 1)
        assert isinstance(result.auteurs_by_role, dict)

    def test_extract_cycle(self, parser):
        """Test cycle number extraction."""
        element = self._get_element(ALBUM_INTEGRAL_HTML)
        result = parser.parse_element(element, 1)
        assert result.cycle == "1"

    def test_extract_composants_ids(self, parser):
        """Test component album IDs extraction for integral albums."""
        element = self._get_element(ALBUM_INTEGRAL_HTML)
        result = parser.parse_element(element, 1)

        assert isinstance(result.composants_ids, list)
        assert 959 in result.composants_ids
        assert 960 in result.composants_ids

    def test_extract_info_strings(self, parser):
        """Test info strings extraction from icons."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert isinstance(result.info_strings, list)

    def test_extract_eo_status(self, parser):
        """Test Edition Originale detection."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert "Edition originale" in result.info_strings

    def test_extract_couverture(self, parser):
        """Test cover image URL extraction."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert result.couverture is not None
        assert "Kookaburra01.jpg" in result.couverture

    def test_extract_dates(self, parser):
        """Test creation and modification date extraction."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        result = parser.parse_element(element, 1)
        assert result.cree_le is not None or result.modifie_le is not None
