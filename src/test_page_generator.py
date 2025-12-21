import unittest

from page_generator import extract_title


class TestPageGenerator(unittest.TestCase):

    def test_extract_title(self):
        markdown = """
# Page Title

## Sub title

Simple text
"""
        title = extract_title(markdown)

        self.assertEqual(title, "Page Title")

    def test_fail_extract_title(self):
        markdown = """
## Page Title

### Sub title

Simple text
"""
        with self.assertRaisesRegex(Exception, "No title found"):
            extract_title(markdown)

        



if __name__ == "__main__":
    unittest.main()