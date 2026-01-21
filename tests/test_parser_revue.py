"""Tests for RevueParser and RevueIssueParser."""
import pytest
from bs4 import BeautifulSoup
from bedetheque.parsers.revue import RevueParser, RevueIssueParser, RevueListParser


class TestRevueIssueParser:
    """Tests for RevueIssueParser."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = RevueIssueParser()

    def _create_revue_main_html(
        self,
        identifiant: int = 12345,
        titre: str = "Numéro 1",
        sommaire: str | None = "Article 1, Article 2",
        has_images: bool = True
    ) -> str:
        """Create test HTML for a revue-main element with siblings."""
        verso_html = ""
        if has_images:
            verso_html = f'''
            <div class="revue-verso">
                <a class="browse-versos" href="https://example.com/verso1.jpg">Verso</a>
                <a class="browse-planches" href="https://example.com/planche1.jpg">Planche</a>
            </div>
            '''
        
        sommaire_html = ""
        if sommaire is not None:
            sommaire_html = f'''
            <div class="autres">
                <p><em>Sommaire : </em>{sommaire}</p>
            </div>
            '''
        
        return f'''
        <html>
        <body>
            <a name="{identifiant}"></a>
            {verso_html}
            <div class="revue-side">
                <div class="couv">
                    <a class="browse-couvertures" href="https://example.com/cover.jpg">
                        <img src="https://example.com/cover_thumb.jpg"/>
                    </a>
                </div>
            </div>
            <div class="revue-main">
                <h3>#{identifiant}. {titre}</h3>
                <ul class="infos">
                    <li><label>Parution :</label> 01/1990</li>
                    <li><label>Editeur :</label> Test Editeur</li>
                    <li><label>Nb Pages :</label> 48</li>
                    <li><label>Créé le :</label> 01/01/2020</li>
                </ul>
                {sommaire_html}
            </div>
        </body>
        </html>
        '''

    def test_extract_id(self):
        """Test ID extraction from anchor name."""
        html = self._create_revue_main_html(identifiant=43712)
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        issue_id = self.parser._extract_id(element)
        
        assert issue_id == 43712

    def test_extract_sommaire_with_content(self):
        """Test sommaire extraction with actual content."""
        html = self._create_revue_main_html(sommaire="Dossier BD, Interview auteur, Critiques")
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        sommaire = self.parser._extract_sommaire(element)
        
        assert sommaire == "Dossier BD, Interview auteur, Critiques"

    def test_extract_sommaire_non_precise(self):
        """Test sommaire extraction with 'Non précisé'."""
        html = self._create_revue_main_html(sommaire="Non précisé")
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        sommaire = self.parser._extract_sommaire(element)
        
        assert sommaire == "Non précisé"

    def test_extract_sommaire_missing(self):
        """Test sommaire extraction when not present."""
        html = self._create_revue_main_html(sommaire=None)
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        sommaire = self.parser._extract_sommaire(element)
        
        assert sommaire is None

    def test_extract_images_supplementaires(self):
        """Test supplementary images extraction from previous sibling."""
        html = self._create_revue_main_html(has_images=True)
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        images = self.parser._extract_images_supplementaires(element)
        
        assert len(images) == 2
        assert "https://example.com/verso1.jpg" in images
        assert "https://example.com/planche1.jpg" in images

    def test_extract_images_supplementaires_missing(self):
        """Test supplementary images extraction when not present."""
        html = self._create_revue_main_html(has_images=False)
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        images = self.parser._extract_images_supplementaires(element)
        
        assert images == []

    def test_parse_element_complete(self):
        """Test full parsing of a revue issue element."""
        html = self._create_revue_main_html(
            identifiant=12345,
            titre="Numéro 1",
            sommaire="Article 1, Article 2"
        )
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        issue = self.parser.parse_element(element, "revue-Test-Magazine")
        
        assert issue.identifiant == 12345
        assert issue.revue_id == "revue-Test-Magazine"
        assert issue.titre == "Numéro 1"
        assert issue.sommaire == "Article 1, Article 2"
        assert issue.parution == "01/1990"
        assert issue.editeur == "Test Editeur"
        assert issue.nb_pages == 48

    def test_extract_numero_combined(self):
        """Test extraction of combined issue numbers like 19/20."""
        html = '''
        <div class="revue-main">
            <h3>#19/20.(A SUIVRE)</h3>
        </div>
        '''
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        titre, numero = self.parser._extract_titre_numero(element)
        
        assert numero == "19/20"
        assert titre == "(A SUIVRE)"

    def test_extract_numero_hors_serie(self):
        """Test extraction of hors-série issues like HS4."""
        html = '''
        <div class="revue-main">
            <h3>#HS4.Architectures De Bandes Dessinées</h3>
        </div>
        '''
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        titre, numero = self.parser._extract_titre_numero(element)
        
        assert numero == "HS4"
        assert titre == "Architectures De Bandes Dessinées"

    def test_extract_numero_hs_with_year(self):
        """Test extraction of HS issues with years in title."""
        html = '''
        <div class="revue-main">
            <h3>#HS7.1978 - 1997, une aventure en bandes dessinées</h3>
        </div>
        '''
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        titre, numero = self.parser._extract_titre_numero(element)
        
        assert numero == "HS7"
        assert titre == "1978 - 1997, une aventure en bandes dessinées"

    def test_extract_numero_supplement(self):
        """Test extraction of supplement issues like 2007supp."""
        html = '''
        <div class="revue-main">
            <h3>#2007supp. 34e Festival d'Angoulême, Grands desseins</h3>
        </div>
        '''
        soup = BeautifulSoup(html, "lxml")
        element = soup.select_one("div.revue-main")
        
        titre, numero = self.parser._extract_titre_numero(element)
        
        assert numero == "2007supp"
        assert titre == "34e Festival d'Angoulême, Grands desseins"


class TestRevueListParser:
    """Tests for RevueListParser."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = RevueListParser()

    def test_parse_revue_list(self):
        """Test parsing a revue listing page."""
        html = '''
        <html>
        <body>
            <ul>
                <li>
                    <a href="/revue-A-SUIVRE.html">A SUIVRE</a>
                    <span>87 numéros</span>
                </li>
                <li>
                    <a href="/revue-Autre-Magazine.html">Autre Magazine</a>
                    <span>25 numéros</span>
                </li>
            </ul>
        </body>
        </html>
        '''
        
        revues = self.parser.parse(html)
        
        assert len(revues) == 2
        assert revues[0].titre == "A SUIVRE"
        assert "revue-A-SUIVRE" in revues[0].url
        assert revues[1].titre == "Autre Magazine"
