from pathlib import Path

import requests

API = "https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show"
DATASET = "ttc-subway-delay-data"

FILES = {
    "TTC Subway Delay Data since 2025.csv": "delays.csv",
    "Code Descriptions.csv": "codes.csv",
}


def download():
    folder = Path("data")
    folder.mkdir(exist_ok=True)

    response = requests.get(API, params={"id": DATASET}, timeout=30)
    response.raise_for_status()
    resources = response.json()["result"]["resources"]
    links = {resource["name"]: resource["url"] for resource in resources}

    for name, filename in FILES.items():
        if name not in links:
            raise RuntimeError(f"{name} is missing. Available: {sorted(links)}")
        file = requests.get(links[name], timeout=120)
        file.raise_for_status()
        (folder / filename).write_bytes(file.content)
        print("Saved", folder / filename)


if __name__ == "__main__":
    download()