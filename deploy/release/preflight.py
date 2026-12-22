"""Validate the isolated Compose profile before any services start."""

import os
import re
from urllib.parse import urlsplit


def check(env):
    profile = env["AWIM_PROFILE"]
    host = env["AWIM_HOST"]
    port = env["AWIM_PORT"]
    if profile not in ("local", "staging") or (profile == "local") != (host == "localhost"):
        raise ValueError("Invalid isolated host/profile pair")
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if not re.fullmatch(rf"{label}(?:\.{label})*", host) or len(host) > 253:
        raise ValueError("Invalid hostname")
    if not re.fullmatch("[1-9][0-9]{0,4}", port) or int(port) > 65535:
        raise ValueError("Invalid HTTPS port")
    if urlsplit(f"https://{host}:{port}").hostname != host:
        raise ValueError("Invalid origin")
    names = ("SECRET", "OTP", "OWNER", "BOOTSTRAP", "RUNTIME")
    secrets = {env["AWIM_" + name] for name in names}
    if len(secrets) != len(names) or any(
        len(s) < 50 or len(set(s)) < 10 or s.startswith(("replace-", "django-insecure-"))
        for s in secrets
    ):
        raise ValueError("Generate independent random secrets")


if __name__ == "__main__":
    check(os.environ)
