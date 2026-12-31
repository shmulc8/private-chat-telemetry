"""Print public DNS and certificate metadata only. No HTTP, cookies, or chat account."""
import datetime
import hashlib
import json
import socket
import ssl
import subprocess

HOST = "s-cdn.anthropic.com"


def inspect():
    alias = subprocess.check_output(
        ["dig", "+short", "CNAME", HOST], timeout=10, text=True
    ).strip().splitlines()
    context = ssl.create_default_context()
    with socket.create_connection((HOST, 443), timeout=12) as sock:
        with context.wrap_socket(sock, server_hostname=HOST) as tls:
            cert = tls.getpeercert()
            leaf = tls.getpeercert(binary_form=True)
    subject = dict(p for rdn in cert["subject"] for p in rdn)
    issuer = dict(p for rdn in cert["issuer"] for p in rdn)
    return {
        "observed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "host": HOST,
        "cname": alias,
        "organization": subject.get("organizationName"),
        "common_name": subject.get("commonName"),
        "issuer": issuer.get("commonName"),
        "explicit_dns_san": ("DNS", HOST) in cert["subjectAltName"],
        "valid_from": cert["notBefore"],
        "valid_to": cert["notAfter"],
        "leaf_sha256": hashlib.sha256(leaf).hexdigest(),
    }


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2))
