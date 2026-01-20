"""
Unit tests for the AuteurParser class.

Tests the parsing of author pages from bedetheque.com HTML.
"""

import pytest
from bedetheque.parsers.auteur import AuteurParser
from bedetheque.models import Auteur
from tests.fixtures import (
    AUTEUR_HTML_MINIMAL,
    AUTEUR_HTML_NO_FIRST_NAME,
    AUTEUR_HTML_INVALID,
)


class TestAuteurParser:
    """Tests for AuteurParser."""

    @pytest.fixture
    def parser(self):
        """Create an AuteurParser instance."""
        return AuteurParser()

    def test_parse_minimal_html(self, parser):
        """
        Test parsing a minimal author page with all required fields.

        Given valid HTML with author ID, name, biography, and photo,
        the parser should extract all fields correctly.
        """
        result = parser.parse(AUTEUR_HTML_MINIMAL)

        assert isinstance(result, Auteur)
        assert result.identifiant == 69
        assert result.nom == "Goscinny"
        assert result.prenom == "René"
        assert result.url == "https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html"

    def test_extract_id_from_og_url(self, parser):
        """Test that author ID is correctly extracted from og:url meta tag."""
        result = parser.parse(AUTEUR_HTML_MINIMAL)
        assert result.identifiant == 69

    def test_extract_name_with_comma_format(self, parser):
        """Test parsing name in 'Nom, Prénom' format from title."""
        result = parser.parse(AUTEUR_HTML_MINIMAL)
        assert result.nom == "Goscinny"
        assert result.prenom == "René"

    def test_extract_name_without_first_name(self, parser):
        """Test parsing author with only last name (no comma in title)."""
        result = parser.parse(AUTEUR_HTML_NO_FIRST_NAME)
        assert result.identifiant == 123
        assert result.nom == "Jodorowsky"
        # First name may be None or extracted differently

    def test_extract_biographie(self, parser):
        """Test biography text extraction from page."""
        result = parser.parse(AUTEUR_HTML_MINIMAL)
        assert result.biographie is not None
        assert "1926" in result.biographie
        assert "Paris" in result.biographie

    def test_extract_birth_info(self, parser):
        """Test birth year extraction from biography text."""
        result = parser.parse(AUTEUR_HTML_MINIMAL)
        assert result.naissance == "1926"

    def test_extract_photo_url(self, parser):
        """Test photo URL extraction from author page."""
        result = parser.parse(AUTEUR_HTML_MINIMAL)
        assert result.photo is not None
        assert "Photo_69.jpg" in result.photo

    def test_extract_canonical_url(self, parser):
        """Test canonical URL extraction from page metadata."""
        result = parser.parse(AUTEUR_HTML_MINIMAL)
        assert result.url == "https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html"

    def test_parse_invalid_html_raises_error(self, parser):
        """Test that parsing HTML without author ID raises ValueError."""
        with pytest.raises(ValueError, match="Could not extract author ID"):
            parser.parse(AUTEUR_HTML_INVALID)
