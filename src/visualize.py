import matplotlib.pyplot as plt
import seaborn as sns

from pandas import DataFrame

from src.io import verify_folder


class Visualizer:
    def __init__(
        self, df: DataFrame, output_dir: str = "output/", country_code: str = "GB"
    ) -> None:
        self.output_dir = output_dir
        self.df = df
        self.country_code = country_code

        verify_folder(output_dir)

    def save_fig(self, filename: str, country_code: str = "") -> None:
        if country_code == "":
            country_code = self.country_code

        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/{filename}_{country_code}.png")
        plt.close()

    def plot_all(self) -> None:
        self.plot_category_distribution()
        self.plot_trending_videos()
        self.plot_engagement_by_category()
        self.plot_views_per_category()

    def plot_category_distribution(self) -> None:
        plt.figure(figsize=(10, 6))
        category_counts = self.df["category"].value_counts()

        sns.barplot(x=category_counts.values, y=category_counts.index)

        plt.title("Trending Videos By Category")
        plt.xlabel("Number of Videos")
        plt.ylabel("Category")

        self.save_fig("category_distribution")

    def plot_trending_videos(self) -> None:
        plt.figure(figsize=(12, 6))

        daily_counts = self.df.groupby("trending_date").size().reset_index(name="count")  # type: ignore

        sns.lineplot(data=daily_counts, x="trending_date", y="count")

        plt.title("Number of Trending Videos Over Time")
        plt.xlabel("Date")
        plt.ylabel("No. Trending Videos")

        self.save_fig("trending_videos_over_time")

    def plot_engagement_by_category(self) -> None:
        plt.figure(figsize=(12, 6))

        sns.barplot(data=self.df, x="category", y="engagement_rate")

        plt.title("Engagement By Category")
        plt.xlabel("Category")
        plt.ylabel("Engagement Rate")
        plt.xticks(rotation=45, ha="right")
        self.save_fig("engagement_by_category")

    def plot_views_per_category(self) -> None:
        plt.figure(figsize=(12, 6))

        views_by_cat = (
            self.df.groupby("category")["views"].mean().sort_values(ascending=False)  # type: ignore
        )

        sns.barplot(x=views_by_cat.values, y=views_by_cat.index)

        plt.title("Average Views By Category")
        plt.xlabel("Average Views")
        plt.ylabel("Category")

        self.save_fig("views_per_category")
