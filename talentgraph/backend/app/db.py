"""
Single shared Neo4j driver instance (works with CognoDB, which speaks the
same Bolt protocol / openCypher dialect as Neo4j).

All queries go through run_query() so that:
  - sessions are always closed
  - connection failures are turned into a clear, catchable exception
    instead of leaking a raw driver traceback to the API layer
"""
from contextlib import contextmanager
from typing import Any

from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable, AuthError, Neo4jError

from .config import settings

_driver = None


class DatabaseUnavailableError(Exception):
    """Raised whenever CognoDB cannot be reached or a query fails."""


def get_driver():
    global _driver
    if _driver is None:
        missing = settings.validate()
        if missing:
            raise DatabaseUnavailableError(
                f"Missing required environment variables: {', '.join(missing)}. "
                "Set BOLT_URI and BOLT_PASSWORD (see .env.example)."
            )
        _driver = GraphDatabase.driver(
            settings.BOLT_URI,
            auth=(settings.BOLT_USER, settings.BOLT_PASSWORD),
        )
    return _driver


def verify_connectivity() -> bool:
    try:
        get_driver().verify_connectivity()
        return True
    except Exception:
        return False


@contextmanager
def get_session():
    try:
        driver = get_driver()
        session = driver.session(database=settings.DATABASE_NAME)
    except DatabaseUnavailableError:
        raise
    except (ServiceUnavailable, AuthError) as exc:
        raise DatabaseUnavailableError(f"Could not connect to CognoDB: {exc}") from exc
    try:
        yield session
    except (ServiceUnavailable, AuthError) as exc:
        raise DatabaseUnavailableError(f"Lost connection to CognoDB: {exc}") from exc
    except Neo4jError as exc:
        raise DatabaseUnavailableError(f"Query failed: {exc}") from exc
    finally:
        session.close()


def run_query(cypher: str, params: dict[str, Any] | None = None) -> list[dict]:
    """Run a parameterised Cypher query and return a list of plain dicts."""
    with get_session() as session:
        result = session.run(cypher, params or {})
        return [record.data() for record in result]


def run_write(cypher: str, params: dict[str, Any] | None = None) -> list[dict]:
    with get_session() as session:
        result = session.execute_write(lambda tx: list(tx.run(cypher, params or {})))
        return [record.data() for record in result]


def close_driver():
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None
