import json
import os
import tempfile
import unittest

import pandas as pd

from src.transform import Transformer


class TestTransformer(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self._create_test_data()

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _create_test_data(self):
        category_data = {
            "items": [
                {"id": "1", "snippet": {"title": "Film & Animation"}},
                {"id": "10", "snippet": {"title": "Music"}},
            ]
        }
        json_path = os.path.join(self.tmpdir, "GB_category_id.json")
        with open(json_path, "w") as f:
            json.dump(category_data, f)

        csv_data = """video_id,trending_date,title,channel_title,category_id,publish_time,tags,views,likes,dislikes,comment_count
abc123,17.14.11,Test Video,Test Channel,1,2017-11-13T17:00:00.000Z,tag1|tag2,1000,100,10,50
def456,17.14.11,Another Video,Other Channel,10,2017-11-13T18:00:00.000Z,music|song,5000,500,20,100"""
        csv_path = os.path.join(self.tmpdir, "GBvideos.csv")
        with open(csv_path, "w") as f:
            f.write(csv_data)

    def test_init_sets_country_code(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        self.assertEqual(transformer.country_code.value, "GB")

    def test_load_category_map(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        transformer.load_category_map()
        self.assertEqual(transformer.category_map["1"], "Film & Animation")
        self.assertEqual(transformer.category_map["10"], "Music")

    def test_load_videos(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        transformer.load_videos()
        self.assertIsInstance(transformer.df, pd.DataFrame)
        self.assertEqual(len(transformer.df), 2)

    def test_transform_adds_category_column(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        transformer.load().transform()
        self.assertIn("category", transformer.df.columns)
        self.assertEqual(transformer.df.iloc[0]["category"], "Film & Animation")

    def test_transform_calculates_engagement(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        transformer.load().transform()
        self.assertIn("engagement", transformer.df.columns)
        self.assertIn("engagement_rate", transformer.df.columns)
        self.assertEqual(transformer.df.iloc[0]["engagement"], 160)

    def test_transform_parses_tags(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        transformer.load().transform()
        self.assertIn("tag_list", transformer.df.columns)
        self.assertEqual(transformer.df.iloc[0]["tag_list"], ["tag1", "tag2"])

    def test_str_raises_when_df_none(self):
        transformer = Transformer(data_path=self.tmpdir, country_code="GB")
        with self.assertRaises(Exception):
            str(transformer)


if __name__ == "__main__":
    unittest.main()
