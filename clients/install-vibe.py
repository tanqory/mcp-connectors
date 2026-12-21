"""Install Tanqory's published Vibe plugins without replacing existing folders."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

VERSION = "1.2.0"
BASE = f"https://github.com/tanqory/mcp-connectors/releases/download/plugins-v{VERSION}"
DIGEST = {
    "store": "3f2b4be1cbedf00acda6e0e5ca107555da1ff022944d046b8b43334a99bb8b4d",
    "partners": "e56c87d098ffb4f970d56545b790ceade7af4e9f67abf5f6cd2959423d95c3b8",
}


def prepare(service, folder):
    name = f"tanqory-{service}"
    with urlopen(f"{BASE}/{name}-portable-{VERSION}.zip", timeout=30) as response:
        data = response.read(1024 * 1024)
    if hashlib.sha256(data).hexdigest() != DIGEST[service]:
        raise ValueError(f"{name} checksum mismatch")
    with ZipFile(io.BytesIO(data)) as archive:
        meta = json.loads(archive.read("plugin.json"))
        servers = json.loads(archive.read("mcp.json"))["mcpServers"]
        url = "https://mcp.tanqory.com" + ("/partners" if service == "partners" else "")
        if (meta["name"], meta["version"], meta["author"]["name"]) != (name, VERSION, "Tanqory"):
            raise ValueError("Unexpected plugin identity")
        if servers != {name: {"type": "streamable-http", "url": url}}:
            raise ValueError("Unexpected server configuration")
        # Only extract after matching the exact published archive.
        archive.extractall(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("service", choices=[*DIGEST, "both"])
    selected = parser.parse_args().service
    services = list(DIGEST) if selected == "both" else [selected]
    root = Path(os.environ.get("VIBE_HOME") or "~/.vibe").expanduser() / "plugins"
    targets = {s: root / f"tanqory-{s}" for s in services}
    for target in targets.values():
        if target.exists() or target.is_symlink():
            parser.error(f"{target} already exists. No plugins installed.")
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root.parent) as tmp:
        for service in services:
            prepare(service, Path(tmp) / service)
        for service, target in targets.items():
            (Path(tmp) / service).rename(target)
            print(f"Installed {target.name} {VERSION}. In Vibe, run /mcp login {target.name}")


if __name__ == "__main__":
    main()
