import os

from dotenv import load_dotenv

from requests.auth import HTTPBasicAuth

import argparse

from src.logger import logger, setup_logger


from src.io import Kaggle
from src.visualize import Visualizer
from src.transform import Transformer


def main():
    load_dotenv()

    KAGGLE_USERNAME = os.getenv("KAGGLE_USERNAME")
    KAGGLE_API_KEY = os.getenv("KAGGLE_API_KEY")

    parser = argparse.ArgumentParser(
        description="Fetches YouTube trending data from Kaggle, transforms it, and generates visualizations"
    )

    parser.add_argument(
        "-v",
        "--version",
        type=int,
        help="Version of the dataset wanted to be utilized by the user",
    )

    parser.add_argument(
        "-nc",
        "--no-cache",
        action="store_true",
        help="when provided will force data to redownload regardless of version",
    )

    parser.add_argument(
        "-d",
        "--data",
        type=str,
        default="data",
        help="the path to the data folder that stores the video csv and category json",
    )

    parser.add_argument(
        "-np",
        "--no-plot",
        action="store_true",
        help="only transform the data dont create the graph png's",
    )

    parser.add_argument(
        "-c",
        "--country",
        default="GB",
        type=str,
        help="Country code for dataset (CA, DE, FR, GB, IN, JP, KR, MX, RU, US)",
    )

    parser.add_argument(
        "-vb",
        "--verbose",
        action="store_true",
        help="Enable verbose logging output",
    )

    args = parser.parse_args()

    setup_logger(args.verbose)
    logger.info(f"ARGS: {args}")

    if KAGGLE_API_KEY is None or KAGGLE_USERNAME is None:
        print("Must set environment variables KAGGLE_USERNAME & KAGGLE_API_KEY")
        return -1
    auth = HTTPBasicAuth(
        username=KAGGLE_USERNAME,
        password=KAGGLE_API_KEY,
    )

    kaggle = Kaggle(auth, country_code=args.country, data_path=args.data)
    kaggle.sync(version=args.version, no_cache=args.no_cache)

    transformer = Transformer(data_path=args.data, country_code=args.country)

    transformer.load()
    transformer.transform()

    if args.no_plot:
        return

    if transformer.df is None:
        raise Exception("Failed to load data")
    vis = Visualizer(transformer.df, country_code=args.country)

    vis.plot_all()


if __name__ == "__main__":
    main()
