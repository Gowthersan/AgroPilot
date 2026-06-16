from __future__ import annotations

import certifi
from beanie import init_beanie
from pymongo.asynchronous.mongo_client import AsyncMongoClient

from app.core.config import Settings
from app.core.logging import get_logger
from app.models import DOCUMENT_MODELS

logger = get_logger(__name__)
mongo_client: AsyncMongoClient | None = None
mongo_connected = False


async def connect_to_mongo(settings: Settings) -> None:
    global mongo_client, mongo_connected
    mongo_client = AsyncMongoClient(settings.mongodb_uri, **_client_options(settings))
    database = mongo_client[settings.mongodb_db_name]
    await init_beanie(database=database, document_models=DOCUMENT_MODELS)
    await database.command("ping")
    mongo_connected = True
    logger.info("Connected to MongoDB database %s", settings.mongodb_db_name)


async def close_mongo_connection() -> None:
    global mongo_connected
    if mongo_client is not None:
        await mongo_client.close()
        mongo_connected = False
        logger.info("MongoDB connection closed")


async def ping_mongo() -> bool:
    if mongo_client is None or not mongo_connected:
        return False
    try:
        await mongo_client.admin.command("ping")
        return True
    except Exception:
        return False


def _client_options(settings: Settings) -> dict:
    options = {
        "serverSelectionTimeoutMS": settings.mongodb_server_selection_timeout_ms,
        "connectTimeoutMS": settings.mongodb_connect_timeout_ms,
        "socketTimeoutMS": settings.mongodb_socket_timeout_ms,
    }
    tls_enabled = settings.mongodb_tls
    if tls_enabled is None:
        tls_enabled = _looks_like_atlas_uri(settings.mongodb_uri)
    if tls_enabled:
        options["tls"] = True
        options["tlsCAFile"] = settings.mongodb_tls_ca_file or certifi.where()
        if settings.mongodb_tls_disable_ocsp_endpoint_check:
            options["tlsDisableOCSPEndpointCheck"] = True
        if settings.mongodb_tls_allow_invalid_certificates:
            options["tlsAllowInvalidCertificates"] = True
    return options


def _looks_like_atlas_uri(uri: str) -> bool:
    lowered = uri.lower()
    return lowered.startswith("mongodb+srv://") or ".mongodb.net" in lowered
