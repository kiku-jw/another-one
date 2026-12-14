"""Fetch the 80 CC0 files used by the deterministic sampler, checking every file."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from urllib.error import URLError
from time import sleep

SAMPLES = Path(__file__).resolve().parent / "samples"
VERSION = "440300901dfe9275fd84e0b7763af1f8443ae62e"
URL = f"https://raw.githubusercontent.com/sgossner/VSCO-2-CE/{VERSION}/"


def fetch(row):
    digest, name = row.split("  ", 1)
    target = (SAMPLES / name).resolve()
    if not target.is_relative_to(SAMPLES) or target.suffix != ".wav":
        raise ValueError("Invalid sample path")
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Local file differs from the published sample: {name}")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            with urlopen(URL + quote(name), timeout=40) as response:
                data = response.read(16 * 1024 * 1024)
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Digest mismatch: {name}")
            with target.open("xb") as output:
                output.write(data)
            return
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            sleep(attempt + 1)


if __name__ == "__main__":
    manifest = (SAMPLES / "SHA256SUMS").read_text("utf-8").splitlines()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, manifest))
    print(f"Verified {len(manifest)} VSCO 2 CE samples.")
