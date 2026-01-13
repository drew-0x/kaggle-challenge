import os
import tempfile
import unittest

import pandas as pd

from src.visualize import Visualizer


class TestVisualizer(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.df = pd.DataFrame(
            {
                "category": ["Music", "Gaming", "Music", "Gaming"],
                "views": [1000, 2000, 1500, 2500],
                "engagement_rate": [0.1, 0.15, 0.12, 0.18],
                "trending_date": pd.to_datetime(
                    ["2017-11-14", "2017-11-14", "2017-11-15", "2017-11-15"]
                ),
            }
        )

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_init_creates_output_dir(self):
        output_dir = os.path.join(self.tmpdir, "output")
        Visualizer(self.df, output_dir=output_dir)
        self.assertTrue(os.path.isdir(output_dir))

    def test_init_sets_attributes(self):
        vis = Visualizer(self.df, output_dir=self.tmpdir, country_code="US")
        self.assertEqual(vis.country_code, "US")
        self.assertEqual(vis.output_dir, self.tmpdir)

    def test_plot_category_distribution_creates_file(self):
        vis = Visualizer(self.df, output_dir=self.tmpdir, country_code="GB")
        vis.plot_category_distribution()
        expected_file = os.path.join(self.tmpdir, "category_distribution_GB.png")
        self.assertTrue(os.path.exists(expected_file))

    def test_plot_trending_videos_creates_file(self):
        vis = Visualizer(self.df, output_dir=self.tmpdir, country_code="GB")
        vis.plot_trending_videos()
        expected_file = os.path.join(self.tmpdir, "trending_videos_over_time_GB.png")
        self.assertTrue(os.path.exists(expected_file))

    def test_plot_engagement_by_category_creates_file(self):
        vis = Visualizer(self.df, output_dir=self.tmpdir, country_code="GB")
        vis.plot_engagement_by_category()
        expected_file = os.path.join(self.tmpdir, "engagement_by_category_GB.png")
        self.assertTrue(os.path.exists(expected_file))

    def test_plot_views_per_category_creates_file(self):
        vis = Visualizer(self.df, output_dir=self.tmpdir, country_code="GB")
        vis.plot_views_per_category()
        expected_file = os.path.join(self.tmpdir, "views_per_category_GB.png")
        self.assertTrue(os.path.exists(expected_file))

    def test_plot_all_creates_all_files(self):
        vis = Visualizer(self.df, output_dir=self.tmpdir, country_code="GB")
        vis.plot_all()
        expected_files = [
            "category_distribution_GB.png",
            "trending_videos_over_time_GB.png",
            "engagement_by_category_GB.png",
            "views_per_category_GB.png",
        ]
        for filename in expected_files:
            filepath = os.path.join(self.tmpdir, filename)
            self.assertTrue(os.path.exists(filepath), f"{filename} not created")


if __name__ == "__main__":
    unittest.main()
