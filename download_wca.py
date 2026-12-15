import pathlib
import zipfile
import requests

API = "https://www.worldcubeassociation.org/api/v0/export/public"
RAW = pathlib.Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

meta = requests.get(API, timeout=30).json()
print("Export date:", meta.get("export_date"))
print("Format version:", meta.get("export_format_version"))

url = meta["tsv_url"]
print("Downloading:", url)

zip_path = RAW / "wca_export_tsv.zip"
with requests.get(url, stream=True, timeout=60) as r:
    r.raise_for_status()
    with open(zip_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)

with zipfile.ZipFile(zip_path) as z:
    z.extractall(RAW)
    print("Extracted files:")
    for name in z.namelist():
        print(" ", name)
