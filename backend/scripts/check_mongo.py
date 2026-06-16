from __future__ import annotations

import asyncio
import socket
import ssl
import sys
from pathlib import Path
from urllib.parse import urlsplit

import certifi
from pymongo import MongoClient
from pymongo.uri_parser import parse_uri

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.core.database import _client_options, close_mongo_connection, connect_to_mongo


def _masked_uri(uri: str) -> str:
    parsed = urlsplit(uri)
    host = parsed.hostname or ""
    if not host and "@" in uri:
        host = uri.rsplit("@", 1)[1].split("/", 1)[0]
    return f"{parsed.scheme}://***@{host}{parsed.path or ''}"


def _probe_host(host: str, port: int = 27017) -> None:
    try:
        with socket.create_connection((host, port), timeout=5):
            print(f"tcp ok: {host}:{port}")
    except OSError as exc:
        print(f"tcp failed: {host}:{port} -> {exc}")


def _probe_tls(host: str, port: int = 27017) -> None:
    try:
        context = ssl.create_default_context(cafile=certifi.where())
        with socket.create_connection((host, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=host) as tls_socket:
                print(f"tls ok: {host}:{port} -> {tls_socket.version()}")
    except Exception as exc:
        print(f"tls failed: {host}:{port} -> {type(exc).__name__}: {exc}")


def _probe_hosts_from_uri(uri: str) -> None:
    try:
        parsed = parse_uri(uri, validate=True)
        for host, port in parsed.get("nodelist", []):
            _probe_host(host, port)
            _probe_tls(host, port)
    except Exception as exc:
        print(f"uri parse failed: {exc}")


def _probe_sync_pymongo(uri: str, db_name: str, options: dict) -> None:
    client = MongoClient(uri, **options)
    try:
        client[db_name].command("buildInfo")
        print("sync pymongo ok")
    except Exception as exc:
        print(f"sync pymongo failed: {type(exc).__name__}: {exc}")
    finally:
        client.close()


async def main() -> None:
    settings = get_settings()
    print("mongodb uri:", _masked_uri(settings.mongodb_uri))
    print("mongodb db:", settings.mongodb_db_name)
    print("client options:", _client_options(settings))
    _probe_hosts_from_uri(settings.mongodb_uri)
    _probe_sync_pymongo(
        settings.mongodb_uri,
        settings.mongodb_db_name,
        _client_options(settings),
    )
    await connect_to_mongo(settings)
    print("mongo ok")
    await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(main())
