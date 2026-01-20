"""
Tests for database connectivity and schema initialization.

These tests validate the connection to Supabase/PostgreSQL and ensure
the database schema can be properly initialized.
"""

import os

import pytest
from sqlalchemy import text


@pytest.mark.integration
class TestDatabaseConnection:
    """Tests for database connectivity."""

    async def test_database_url_configured(self):
        """
        Test that DATABASE_URL environment variable is configured.
        
        The database URL must be set in the .env file for the application
        to connect to Supabase.
        """
        db_url = os.getenv("DATABASE_URL")
        assert db_url is not None, "DATABASE_URL not found in .env file"

    async def test_database_connection(self, db):
        """
        Test basic database connection.
        
        Verifies that we can connect to the database and execute a simple
        query to get the PostgreSQL version.
        """
        async with db.engine.connect() as conn:
            result = await conn.execute(text("SELECT version();"))
            row = result.fetchone()
            
            assert row is not None
            assert "PostgreSQL" in row[0]

    async def test_schema_initialization(self, db):
        """
        Test that the database schema is properly initialized.
        
        The db fixture already calls init_schema(), so this test verifies
        that no exceptions were raised during initialization.
        """
        # If we get here, schema was initialized successfully by the fixture
        assert db is not None
        assert db.engine is not None
