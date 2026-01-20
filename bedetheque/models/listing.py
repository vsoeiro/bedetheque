from pydantic import BaseModel


class SerieListItem(BaseModel):
    """
    Pydantic model representing a series item in a listing.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the series.
    titre : str
        Series title.
    url : str
        URL to the series page.
    """

    identifiant: int
    titre: str
    url: str


class AuteurListItem(BaseModel):
    """
    Pydantic model representing an author item in a listing.

    Attributes
    ----------
    identifiant : int
        Unique identifier for the author.
    nom : str
        Author's name.
    url : str
        URL to the author's page.
    """

    identifiant: int
    nom: str
    url: str

