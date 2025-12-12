import unittest

from htmlnode import HTMLNode

class TestHTMLNode(unittest.TestCase):
    
    def test_empty_node(self):
        node = HTMLNode()
        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_node_with_props(self):
        node = HTMLNode(
            tag="img", 
            props={
                "src": "image.jpg",
                "alt": "This is image",
                "width": 500,
                "height": 600
                }
            )
        
        self.assertEqual(node.props_to_html(), 'src="image.jpg" alt="This is image" width="500" height="600"')

    def test_set_fields(self):
        node = HTMLNode(tag="h1", value="Static Site Geneartor")
        self.assertEqual(node.tag, "h1")
        self.assertEqual(node.value, "Static Site Geneartor")
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)


if __name__ == "__main__":
    unittest.main()