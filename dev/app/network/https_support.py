# Codex version: HTTPS support added for the iPad client server.
from __future__ import annotations

import socket
import ssl
import subprocess
from pathlib import Path
from typing import Protocol


ROOT = Path(__file__).resolve().parent
CERT_DIR = ROOT / "certs"
CERT_FILE = CERT_DIR / "localhost.crt"
KEY_FILE = CERT_DIR / "localhost.key"
OPENSSL_CONFIG = CERT_DIR / "openssl.cnf"


class SocketServer(Protocol):
    socket: object


def local_ip_addresses() -> list[str]:
    addresses = {"127.0.0.1"}

    try:
        hostname = socket.gethostname()
        for result in socket.getaddrinfo(hostname, None, socket.AF_INET):
            addresses.add(result[4][0])
    except OSError:
        pass

    return sorted(addresses)


def write_openssl_config() -> None:
    ip_entries = "\n".join(
        f"IP.{index} = {address}" for index, address in enumerate(local_ip_addresses(), start=1)
    )

    OPENSSL_CONFIG.write_text(
        f"""[req]
default_bits = 2048
prompt = no
default_md = sha256
distinguished_name = dn
x509_extensions = v3_req

[dn]
CN = localhost

[v3_req]
subjectAltName = @alt_names

[alt_names]
DNS.1 = localhost
{ip_entries}
""",
        encoding="utf-8",
    )


def ensure_certificate() -> None:
    if CERT_FILE.exists() and KEY_FILE.exists():
        return

    CERT_DIR.mkdir(exist_ok=True)
    write_openssl_config()

    try:
        subprocess.run(
            [
                "openssl",
                "req",
                "-x509",
                "-nodes",
                "-days",
                "365",
                "-newkey",
                "rsa:2048",
                "-keyout",
                str(KEY_FILE),
                "-out",
                str(CERT_FILE),
                "-config",
                str(OPENSSL_CONFIG),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        raise RuntimeError(
            "Could not generate HTTPS certificate. Install OpenSSL or create "
            f"{CERT_FILE.name} and {KEY_FILE.name} inside {CERT_DIR}."
        ) from error


def wrap_https(server: SocketServer) -> None:
    ensure_certificate()
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)
    server.socket = context.wrap_socket(server.socket, server_side=True)
