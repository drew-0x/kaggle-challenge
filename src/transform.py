import pandas as pd

import json

from src.io import CountryCode, CSV_FILENAME, JSON_FILENAME, verify_folder


class Transformer:
    def __init__(self, data_path: str = "data", country_code: str = "GB") -> None:
        self.data_path: str = data_path
        self.country_code: CountryCode = CountryCode(country_code)
        self.category_map: dict[str, str] = {}
        self.df: pd.DataFrame | None = None

    def __str__(self) -> str:
        if self.df is None:
            raise Exception("dataframe cannot be None")

        return str(self.df.head())

    def load(self) -> "Transformer":
        verify_folder(self.data_path)
        self.load_category_map()
        self.load_videos()
        return self

    def load_category_map(self, json_path: str | None = None) -> None:
        if json_path is None:
            json_path = f"{self.data_path}/{self.country_code.value}{JSON_FILENAME}"

        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)

        self.category_map = {
            item["id"]: item["snippet"]["title"] for item in data["items"]
        }

    def load_videos(self, csv_path: str | None = None) -> None:
        if csv_path is None:
            csv_path = f"{self.data_path}/{self.country_code.value}{CSV_FILENAME}"

        self.df = pd.read_csv(
            csv_path,
            dtype={"category_id": str},
            parse_dates=["publish_time"],
            encoding="utf-8",
            encoding_errors="replace",
        )

    def transform(self) -> "Transformer":
        self.parse_dates()
        self.enrich_categories()
        self.calculate_engagement()
        self.parse_tags()
        return self

    def parse_dates(self) -> None:
        if self.df is None:
            raise Exception("dataframe cannot be None")

        self.df["trending_date"] = pd.to_datetime(
            self.df["trending_date"], format="%y.%d.%m"
        )

    def enrich_categories(self) -> None:
        if self.df is None:
            raise Exception("dataframe cannot be None")

        self.df["category"] = (
            self.df["category_id"].map(self.category_map).fillna("Unknown")  # type: ignore
        )

    def calculate_engagement(self) -> None:
        if self.df is None:
            raise Exception("dataframe cannot be None")

        self.df["engagement"] = (
            self.df["likes"] + self.df["dislikes"] + self.df["comment_count"]
        )

        self.df["engagement_rate"] = self.df["engagement"] / self.df["views"].replace(
            0, 1
        )

        self.df["like_ratio"] = self.df["likes"] / (
            self.df["likes"] + self.df["dislikes"]
        ).replace(0, 1)

    def parse_tags(self) -> None:
        if self.df is None:
            raise Exception("dataframe cannot be None")

        self.df["tag_list"] = self.df["tags"].apply(
            lambda x: [tag.strip('"') for tag in x.split("|")] if pd.notna(x) else []
        )
