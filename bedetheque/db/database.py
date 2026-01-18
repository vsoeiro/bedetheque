import sqlite3
from pathlib import Path


class Database:
    """
    SQLite database connection manager.

    Manages connection lifecycle and schema initialization for the
    bedetheque SQLite database.

    Parameters
    ----------
    db_path : str or Path, optional
        Path to the SQLite database file. Default is "bedetheque.db".

    Examples
    --------
    >>> with Database() as db:
    ...     db.init_schema()
    """

    def __init__(self, db_path: str | Path = "bedetheque.db"):
        self.db_path = Path(db_path)
        self._connection: sqlite3.Connection | None = None

    @property
    def connection(self) -> sqlite3.Connection:
        if self._connection is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._connection

    def connect(self) -> sqlite3.Connection:
        """
        Connect to the database.

        Returns
        -------
        sqlite3.Connection
            The database connection object.
        """
        self._connection = sqlite3.connect(self.db_path)
        self._connection.row_factory = sqlite3.Row
        return self._connection

    def close(self) -> None:
        """
        Close the database connection.

        Safely closes the connection if one exists.
        """
        if self._connection:
            self._connection.close()
            self._connection = None

    def init_schema(self) -> None:
        """
        Create database tables if they don't exist.

        Creates the following tables:
        - auteurs: Author information
        - series: Comic book series
        - albums: Individual comic books
        - album_auteurs: Author-album relationships
        """
        cursor = self.connection.cursor()

        # Auteurs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS auteurs (
                identifiant INTEGER PRIMARY KEY,
                nom TEXT NOT NULL,
                prenom TEXT,
                naissance TEXT,
                nationalite TEXT,
                deces TEXT,
                biographie TEXT,
                photo TEXT,
                url TEXT
            )
        """)

        # Series table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS series (
                identifiant INTEGER PRIMARY KEY,
                titre TEXT NOT NULL,
                genre TEXT,
                origine TEXT,
                langue TEXT,
                statut TEXT,
                tags TEXT,
                resume TEXT,
                couverture TEXT,
                url TEXT
            )
        """)

        # Albums table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS albums (
                identifiant INTEGER PRIMARY KEY,
                identifiant_serie INTEGER,
                titre TEXT NOT NULL,
                numero TEXT,
                depot_legal TEXT,
                achev_impr TEXT,
                estimation TEXT,
                editeur TEXT,
                format TEXT,
                isbn TEXT,
                planches INTEGER,
                poids TEXT,
                autres_infos TEXT,
                info_edition TEXT,
                cree_le TEXT,
                modifie_le TEXT,
                collection TEXT,
                couverture TEXT,
                albums_composants TEXT,
                FOREIGN KEY (identifiant_serie) REFERENCES series(identifiant)
            )
        """)

        # Album-Auteur relationship table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS album_auteurs (
                album_id INTEGER,
                auteur_id INTEGER,
                role TEXT NOT NULL,
                PRIMARY KEY (album_id, auteur_id, role),
                FOREIGN KEY (album_id) REFERENCES albums(identifiant),
                FOREIGN KEY (auteur_id) REFERENCES auteurs(identifiant)
            )
        """)

        # Revues table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS revues (
                url TEXT PRIMARY KEY,
                titre TEXT NOT NULL,
                editeur TEXT,
                periodicite TEXT,
                date_debut TEXT,
                date_fin TEXT,
                nb_numeros INTEGER
            )
        """)

        # Revue Numeros table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS revue_numeros (
                identifiant INTEGER PRIMARY KEY,
                identifiant_revue TEXT,
                titre TEXT NOT NULL,
                numero TEXT,
                parution TEXT,
                editeur TEXT,
                periodicite TEXT,
                nb_pages INTEGER,
                reliure TEXT,
                prix TEXT,
                estimation TEXT,
                cree_le TEXT,
                modifie_le TEXT,
                sommaire TEXT,
                couverture TEXT,
                FOREIGN KEY (identifiant_revue) REFERENCES revues(url)
            )
        """)

        self.connection.commit()

    def __enter__(self) -> "Database":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
