import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import update_roadmap  # noqa: E402
from update_eol import LABELS as EOL_LABELS  # noqa: E402

VERSIONS = {
    "release": "15.10",
    "development": "15.11",
    "roadmap_reviewed": "15.10",
    "supported": ["15.10"],
    "nearing": [],
    "eol": [],
    "schedule": [{"label": "15.10.x", "dir": "15.10", "eol": "2027-12-01"}],
}

PAGE = "\n".join(
    ["Title", "", update_roadmap.begin("releases"), update_roadmap.end("releases"), "",
     update_roadmap.begin("related"), update_roadmap.end("related"), ""]
)


class RenderTest(unittest.TestCase):
    def test_every_documentation_language_is_covered(self):
        self.assertEqual(set(update_roadmap.LABELS), set(EOL_LABELS))

    def test_releases_name_both_versions_and_link_the_release_notes(self):
        text = "\n".join(update_roadmap.render_releases(VERSIONS, update_roadmap.LABELS["en"]))
        self.assertIn("releases/tag/fess-15.10.0", text)
        self.assertIn("15.11", text)

    def test_related_links_the_experimental_list_of_the_current_release(self):
        text = "\n".join(update_roadmap.render_related(VERSIONS, update_roadmap.LABELS["ja"]))
        self.assertIn("<15.10/config/experimental-features.html>", text)
        self.assertIn("<eol.html>", text)


class MainTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = pathlib.Path(directory.name)
        for lang in update_roadmap.LABELS:
            (self.root / lang).mkdir()
            (self.root / lang / "roadmap.rst").write_text(PAGE, encoding="utf-8")
        original = update_roadmap.ROOT
        update_roadmap.ROOT = self.root
        self.addCleanup(setattr, update_roadmap, "ROOT", original)

    def run_main(self, argv, **changes):
        data = dict(VERSIONS, **changes)
        (self.root / "versions.json").write_text(json.dumps(data), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return update_roadmap.main(argv)

    def test_check_fails_until_the_pages_are_generated(self):
        self.assertEqual(self.run_main(["--check"]), 1)
        self.assertEqual(self.run_main([]), 0)
        self.assertEqual(self.run_main(["--check"]), 0)

    def test_check_fails_when_a_new_release_has_not_been_reviewed(self):
        self.assertEqual(self.run_main([], roadmap_reviewed="15.9"), 0)
        self.assertEqual(self.run_main(["--check"], roadmap_reviewed="15.9"), 1)

    def test_a_missing_review_marker_is_an_error(self):
        self.assertEqual(self.run_main(["--check"], roadmap_reviewed=None), 2)

    def test_a_page_without_markers_is_an_error(self):
        (self.root / "ja" / "roadmap.rst").write_text("Title\n", encoding="utf-8")
        self.assertEqual(self.run_main([]), 2)


if __name__ == "__main__":
    unittest.main()
