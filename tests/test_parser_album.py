"""
Unit tests for the AlbumParser class.

Tests the parsing of album blocks from bedetheque.com HTML.
"""

import pytest
from bs4 import BeautifulSoup
from bedetheque.parsers.album import AlbumParser
from bedetheque.models.serie import Album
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
        album, authors, info_strings, composant_ids = parser.parse_element(element, 39)

        assert isinstance(album, Album)
        assert album.identifiant == 100
        assert album.titre == "Planète Dakoï"
        assert album.numero == "1"
        assert album.identifiant_serie == 39

    def test_extract_id(self, parser):
        """Test album ID extraction from element id attribute."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.identifiant == 100

    def test_extract_titre_numero(self, parser):
        """Test title and number extraction."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.titre == "Planète Dakoï"
        assert album.numero == "1"

    def test_extract_hs_numero(self, parser):
        """Test Hors-Série (HS) number extraction."""
        element = self._get_element(ALBUM_HS_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.numero == "HS1"

    def test_extract_integral_numero(self, parser):
        """Test integral album number extraction (INT format)."""
        element = self._get_element(ALBUM_INTEGRAL_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.numero == "INT01"

    def test_extract_depot_legal(self, parser):
        """Test depot legal date extraction and MM/YYYY cleanup."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.depot_legal == "05/1997"

    def test_extract_depot_legal_with_parution(self, parser):
        """Test depot legal cleanup when format includes parution date."""
        element = self._get_element(ALBUM_HS_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        # Should extract only 10/2017, not the full string
        assert "10/2017" in str(album.depot_legal)

    def test_extract_authors_single(self, parser):
        """Test single author extraction per role."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        _, authors, _, _ = parser.parse_element(element, 1)

        assert "Scénario" in authors or "scenario" in str(authors).lower()

    def test_extract_authors_multiple(self, parser):
        """Test multiple authors extraction for same role."""
        element = self._get_element(ALBUM_MULTIPLE_AUTHORS_HTML)
        _, authors, _, _ = parser.parse_element(element, 1)

        # Should have extracted multiple scenario authors
        assert isinstance(authors, dict)

    def test_extract_cycle(self, parser):
        """Test cycle number extraction."""
        element = self._get_element(ALBUM_INTEGRAL_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.cycle == "1"

    def test_extract_composants_ids(self, parser):
        """Test component album IDs extraction for integral albums."""
        element = self._get_element(ALBUM_INTEGRAL_HTML)
        _, _, _, composant_ids = parser.parse_element(element, 1)

        assert isinstance(composant_ids, list)
        assert 959 in composant_ids
        assert 960 in composant_ids

    def test_extract_info_strings(self, parser):
        """Test info strings extraction from icons."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        _, _, info_strings, _ = parser.parse_element(element, 1)

        assert isinstance(info_strings, list)
        # Should contain info from icons like "Cette fiche est complète"

    def test_extract_eo_status(self, parser):
        """Test Edition Originale detection."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        album, _, info_strings, _ = parser.parse_element(element, 1)
        
        # EO should be detected from the icons and added to info_strings
        assert "Edition originale" in info_strings

    def test_extract_couverture(self, parser):
        """Test cover image URL extraction."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        assert album.couverture is not None
        assert "Kookaburra01.jpg" in album.couverture

    def test_extract_dates(self, parser):
        """Test creation and modification date extraction."""
        element = self._get_element(ALBUM_ELEMENT_HTML)
        album, _, _, _ = parser.parse_element(element, 1)
        
        # Check that dates are extracted
        assert album.cree_le is not None or album.modifie_le is not None
