import unittest

from textnode import TextNode, TextType, split_nodes_delimiter


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_url_is_none(self):
        node = TextNode("This is a text node", TextType.BOLD)
        self.assertIsNone(node.url)
    
    def test_url_is_not_none(self):
        node = TextNode("This is a text node", TextType.LINK, "https://google.com")
        self.assertEqual(node.url, "https://google.com")

    def test_not_eq(self): 
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.LINK, "https://google.com")
        self.assertNotEqual(node, node2)
    
    def test_is_set_fields(self):
        node = TextNode("This is a text node", TextType.LINK, "https://google.com")
        self.assertEqual(node.text, "This is a text node")
        self.assertEqual(node.text_type, TextType.LINK)
        self.assertEqual(node.url, "https://google.com")
     
    def test_split_nodes_delimiter_bold(self):

        node = TextNode("This is text with a **bolded phrase** in the middle", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)

        print("new_nodes:", new_nodes)

        self.assertListEqual(new_nodes, [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("bolded phrase", TextType.BOLD),
            TextNode(" in the middle", TextType.TEXT)
        ])

    def test_split_nodes_delimiter_not_found(self):
        
        node = TextNode("This is text with a **bolded phrase* in the middle", TextType.TEXT)
        
        with self.assertRaisesRegex(ValueError, "a matching closing delimiter is not found"):
            split_nodes_delimiter([node], "**", TextType.BOLD)

    def test_split_nodes_delimiter_multiple_delimeters(self):

        node = TextNode("This is text with a **bolded phrase** in the middle **bolded phrase 2**", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)

        self.assertListEqual(new_nodes, [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("bolded phrase", TextType.BOLD),
            TextNode(" in the middle ", TextType.TEXT),
            TextNode("bolded phrase 2", TextType.BOLD),
        ])

    def test_split_nodes_delimiter_multiple_input_nodes(self):
        node1 = TextNode("This is text with a `code block` word", TextType.TEXT)
        node2 = TextNode("This is text with a **bolded phrase** in the middle", TextType.TEXT)
        node3 = TextNode("code block", TextType.CODE)

        new_nodes = split_nodes_delimiter([
            TextNode("This is text with a `code block` word", TextType.TEXT), 
            TextNode("This is text with a **bolded phrase** in the middle", TextType.TEXT),
            TextNode("code block", TextType.CODE)
        ], "**", TextType.BOLD)

        self.assertListEqual(new_nodes, [
            TextNode("This is text with a `code block` word", TextType.TEXT), 
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("bolded phrase", TextType.BOLD),
            TextNode(" in the middle", TextType.TEXT),
            TextNode("code block", TextType.CODE)
        ])


if __name__ == "__main__":
    unittest.main()