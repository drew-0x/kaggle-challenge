import os
import shutil
import zipfile
import requests
from enum import Enum

from src.logger import logger
from requests.auth import HTTPBasicAuth

BASE_URL = "https://www.kaggle.com/api/v1"
OWNER_SLUG = "datasnaek"
DATASET_SLUG = "youtube-new"
CSV_FILENAME = "videos.csv"
JSON_FILENAME = "_category_id.json"


class CountryCode(Enum):
    Canada = "CA"
    Germany = "DE"
    France = "FR"
    UnitedKingdom = "GB"
    India = "IN"
    Japan = "JP"
    Korea = "KR"
    Mexico = "MX"
    Russia = "RU"
    UnitedStates = "US"


class Kaggle:
    def __init__(
        self,
        auth: HTTPBasicAuth,
        country_code: str = "GB",
        data_path: str = "data",
    ) -> None:
        self.auth = auth
        self.country_code = country_code
        self.data_path = data_path

        if logger is not None:
            self.logger = logger

        verify_folder(data_path)

    def sync(
        self, version: int | None = None, no_cache: bool = False
    ) -> None:
        if no_cache:
            clear_folder(self.data_path)
            target_version = version if version else self.check_latest()
            self.download(target_version)
            return

        remote_version = version if version else self.check_latest()

        try:
            local_version = self.get_local_version()

            if remote_version > local_version:
                logger.info(f"Newer version available ({local_version} -> {remote_version}), downloading...")
                clear_folder(self.data_path)
                self.download(remote_version)
            else:
                logger.info(f"Local version {local_version} is up to date")
        except FileNotFoundError:
            logger.info(f"No local data found, downloading version {remote_version}...")
            self.download(remote_version)

    def check_latest(self) -> int:
        url = f"{BASE_URL}/datasets/view/{OWNER_SLUG}/{DATASET_SLUG}"

        with requests.get(url=url, auth=self.auth) as r:
            r.raise_for_status()

            metadata = r.json()

            logger.info(f"Getting latest dataset information from: {url}")

            return metadata["currentVersionNumberNullable"]

    def set_local_version(self, version: int) -> None:
        version_path = f"{self.data_path}/.version"
        with open(version_path, "w") as f:
            f.write(f"VERSION={version}")

    def get_local_version(self) -> int:
        version_path = f"{self.data_path}/.version"
        try:
            with open(version_path, "r") as f:
                data = f.readline().split("=")
        except FileNotFoundError:
            raise FileNotFoundError(".version file does not exist")

        return int(data[1])

    def download(self, version: int) -> None:

        url = f"{BASE_URL}/datasets/download/{OWNER_SLUG}/{DATASET_SLUG}?datasetVersionNumber={version}"
        logger.info(f"Downloading from: {url}")

        with requests.get(
            url=url,
            auth=self.auth,
            stream=True,
        ) as r:
            r.raise_for_status()

            filename = f"data/archive_{str(version)}.zip"

            with open(filename, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)

            with zipfile.ZipFile(filename) as zip:
                zip.extractall(f"{self.data_path}/")

            self.set_local_version(version)
            os.remove(filename)


def verify_folder(directory_path: str) -> None:
    if not os.path.isdir(directory_path):
        try:
            os.makedirs(directory_path)
            logger.info(f"Created directory {directory_path}")
        except Exception as e:
            logger.error(f"Error creating directory: {e}")


def clear_folder(directory_path: str) -> None:
    for item in os.listdir(directory_path):
        item_path = os.path.join(directory_path, item)
        if os.path.isfile(item_path):
            os.remove(item_path)
        else:
            shutil.rmtree(item_path)
