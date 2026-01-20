"""
Shared test fixtures for parser tests.

This module contains sample HTML fragments used across parser tests.
These fixtures represent realistic HTML structures from bedetheque.com.
"""

# --- Auteur Page Fixtures ---
AUTEUR_HTML_MINIMAL = """
<!DOCTYPE html>
<html>
<head>
    <title>Goscinny, René - Bibliographie, BD, photo, biographie</title>
    <meta property="og:url" content="https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html" />
    <link rel="canonical" href="https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html" />
</head>
<body>
    <h1>Goscinny, René</h1>
    <div class="biographie">
        Né en 1926 à Paris, René Goscinny est l'un des plus grands scénaristes de BD.
    </div>
    <div class="auteur-photo">
        <img src="https://www.bedetheque.com/media/Photos/Photo_69.jpg" alt="photo auteur"/>
    </div>
</body>
</html>
"""

AUTEUR_HTML_NO_FIRST_NAME = """
<!DOCTYPE html>
<html>
<head>
    <title>Jodorowsky - Bibliographie</title>
    <meta property="og:url" content="https://www.bedetheque.com/auteur-123-BD-Jodorowsky.html" />
</head>
<body>
    <h1>Jodorowsky</h1>
</body>
</html>
"""

AUTEUR_HTML_INVALID = """
<!DOCTYPE html>
<html>
<head>
    <title>Page sans auteur</title>
</head>
<body>
    <p>Contenu quelconque</p>
</body>
</html>
"""


# --- Serie Page Fixtures ---
SERIE_HTML_MINIMAL = """
<!DOCTYPE html>
<html>
<head>
    <title>Astérix - BD, informations, cotes</title>
    <meta property="og:url" content="https://www.bedetheque.com/serie-1-BD-Asterix.html" />
    <meta property="og:description" content="L'histoire de valeureux Gaulois résistant à l'envahisseur romain." />
    <meta property="og:image" content="https://www.bedetheque.com/media/Couvertures/Asterix_01.jpg" />
    <link rel="canonical" href="https://www.bedetheque.com/serie-1-BD-Asterix.html" />
</head>
<body>
    <h1>Astérix</h1>
    <ul class="infos-serie">
        <li><label>Genre :</label> Humour</li>
        <li><label>Origine :</label> Europe</li>
        <li><label>Parution :</label> Série finie</li>
    </ul>
    <div class="tags">
        <a href="https://www.bedetheque.com/?RechMotCle=Aventure">Aventure</a>
        <a href="https://www.bedetheque.com/?RechMotCle=Humour">Humour</a>
    </div>
</body>
</html>
"""

SERIE_HTML_WITH_ALBUMS = """
<!DOCTYPE html>
<html>
<head>
    <title>Kookaburra - BD, informations, cotes</title>
    <meta property="og:url" content="https://www.bedetheque.com/serie-39-BD-Kookaburra.html" />
</head>
<body>
    <h1>Kookaburra</h1>
    <ul class="liste-albums">
        <li class="album">
            <a name="100"></a>
            <div class="album-main">
                <h3><a class="titre"><span itemprop="name">1. Planète Dakoï</span></a></h3>
            </div>
            <ul class="infos">
                <li><label>Scénario :</label> <a href="/auteur-50-BD-Crisse.html">Crisse</a></li>
                <li><label>Dessin :</label> <a href="/auteur-50-BD-Crisse.html">Crisse</a></li>
                <li><label>Dépot légal :</label> 05/1997</li>
            </ul>
            <div class="couv">
                <img src="https://www.bedetheque.com/media/Couvertures/Kookaburra01.jpg" />
            </div>
        </li>
    </ul>
</body>
</html>
"""


# --- Album Block Fixtures ---
ALBUM_ELEMENT_HTML = """
<li class="album">
    <a name="100"></a>
    <div class="album-main">
        <h3><a class="titre"><span itemprop="name">1. Planète Dakoï</span></a></h3>
    </div>
    <ul class="infos">
        <li><label>Scénario :</label> <a href="/auteur-50-BD-Crisse.html">Crisse</a></li>
        <li><label>Dessin :</label> <a href="/auteur-50-BD-Crisse.html">Crisse</a></li>
        <li><label>Dépot légal :</label> 05/1997</li>
        <li><label>Créé le :</label> 01/01/1997 (modifié le 15/06/2020)</li>
    </ul>
    <div class="couv">
        <img src="https://www.bedetheque.com/media/Couvertures/Kookaburra01.jpg" />
    </div>
    <a href="/?RechEO=1">EO</a>
    <i title="Cette fiche est complète"></i>
</li>
"""

ALBUM_HS_HTML = """
<li class="album">
    <a name="200"></a>
    <div class="album-main">
        <h3><a class="titre"><span itemprop="name">HS1. Numéro Hors-Série</span></a></h3>
    </div>
    <ul class="infos">
        <li><label>Scénario :</label> <a href="/auteur-1-BD-Author.html">Author</a></li>
        <li><label>Dépot légal :</label> 10/2017 (Parution le 04/10/2017)</li>
    </ul>
</li>
"""

ALBUM_INTEGRAL_HTML = """
<li class="album">
    <a name="300"></a>
    <div class="album-main">
        <h3><a class="titre"><span itemprop="name">INT01. Intégrale complète</span></a></h3>
    </div>
    <ul class="infos">
        <li><label>Scénario :</label> <a href="/auteur-1-BD-Author.html">Author</a></li>
        <li><label>Cycle :</label> 1</li>
    </ul>
    <p>
        <em>Albums composant l'intégrale :</em>
        <a href="/BD-Test-Tome-1-959.html">Tome 1</a>,
        <a href="/BD-Test-Tome-2-960.html">Tome 2</a>
    </p>
</li>
"""

ALBUM_MULTIPLE_AUTHORS_HTML = """
<li class="album">
    <a name="400"></a>
    <div class="album-main">
        <h3><a class="titre"><span itemprop="name">1. Album avec plusieurs auteurs</span></a></h3>
    </div>
    <ul class="infos">
        <li><label>Scénario :</label> 
            <a href="/auteur-1-BD-Author1.html">Author1</a>,
            <a href="/auteur-2-BD-Author2.html">Author2</a>
        </li>
        <li><label>Dessin :</label> <a href="/auteur-3-BD-Artist.html">Artist</a></li>
        <li><label>Couleurs :</label> <a href="/auteur-4-BD-Colorist.html">Colorist</a></li>
    </ul>
</li>
"""


# --- Listing Page Fixtures ---
SERIE_LISTING_HTML = """
<!DOCTYPE html>
<html>
<body>
    <ul class="nav-liste">
        <li><a href="https://www.bedetheque.com/serie-1-BD-Asterix.html">Astérix</a></li>
        <li><a href="https://www.bedetheque.com/serie-39-BD-Kookaburra.html">Kookaburra</a></li>
        <li><a href="https://www.bedetheque.com/serie-100-BD-Blake-et-Mortimer.html">Blake et Mortimer</a></li>
    </ul>
</body>
</html>
"""

AUTEUR_LISTING_HTML = """
<!DOCTYPE html>
<html>
<body>
    <ul class="nav-liste">
        <li><a href="https://www.bedetheque.com/auteur-69-BD-Goscinny-Rene.html">Goscinny, René</a></li>
        <li><a href="https://www.bedetheque.com/auteur-50-BD-Crisse.html">Crisse</a></li>
    </ul>
</body>
</html>
"""


# --- Revue Page Fixtures ---
REVUE_HTML_MINIMAL = """
<!DOCTYPE html>
<html>
<head>
    <title>Journal de Spirou - Revue BD</title>
    <meta property="og:url" content="https://www.bedetheque.com/revue-spirou.html" />
</head>
<body>
    <h1>Journal de Spirou</h1>
    <ul class="liste-numeros">
        <li id="numero_1" class="numero">
            <a href="/revue-spirou-1.html">
                <span class="num">1</span>
                <span class="titre">Numéro 1</span>
            </a>
            <ul class="infos">
                <li><label>Parution :</label> 21/04/1938</li>
            </ul>
            <img class="couverture" src="https://www.bedetheque.com/media/Revues/spirou1.jpg" />
        </li>
    </ul>
</body>
</html>
"""

REVUE_LISTING_HTML = """
<!DOCTYPE html>
<html>
<body>
    <ul class="nav-liste">
        <li><a href="https://www.bedetheque.com/revue-spirou.html">Journal de Spirou</a></li>
        <li><a href="https://www.bedetheque.com/revue-tintin.html">Journal de Tintin</a></li>
    </ul>
</body>
</html>
"""
