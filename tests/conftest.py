"""
Pytest configuration and shared fixtures for bedetheque tests.

This module provides common fixtures used across all test modules,
including database and HTTP session management.
"""

import pytest
from dotenv import load_dotenv

from bedetheque.db.database import Database
from bedetheque.http.session import BedethequeSession


@pytest.fixture(scope="session", autouse=True)
def load_env():
    """Load environment variables from .env file."""
    load_dotenv()


@pytest.fixture
async def db():
    """
    Provide a Database instance with initialized schema.
    
    Yields
    ------
    Database
        An initialized database instance.
    """
    database = Database()
    await database.init_schema()
    yield database
    await database.close()


@pytest.fixture
async def http_session():
    """
    Provide a BedethequeSession for HTTP requests.
    
    Yields
    ------
    BedethequeSession
        An active HTTP session for scraping.
    """
    async with BedethequeSession() as session:
        yield session
