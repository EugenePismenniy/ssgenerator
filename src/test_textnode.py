import unittest

from textnode import (
    TextNode, 
    TextType,
    BlockType,
    split_nodes_delimiter, 
    extract_markdown_images, 
    extract_markdown_links, 
    split_nodes_image, 
    split_nodes_link,
    text_to_textnodes,
    markdown_to_blocks,
    block_to_block_type
)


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


    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )
        self.assertListEqual([
            ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
            ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg")
        ], matches)

    def test_extract_markdown_images_no_images(self):
        matches = extract_markdown_images(
            "This is a simple text"
        )
        self.assertListEqual([], matches)

    def test_extract_markdown_images_wrong_format(self):
        matches = extract_markdown_images(
            "This is text with a [rick roll](https://i.imgur.com/aKaOqIh.gif)"
        )
        self.assertListEqual([], matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        )
        self.assertListEqual([("to boot dev", "https://www.boot.dev"), ("to youtube", "https://www.youtube.com/@bootdotdev")], matches)



    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_without_images(self):
        node = TextNode(
            "This is text without any images",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text without any images", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_split_images_multiple_input_nodes(self):
        new_nodes = split_nodes_image([
            TextNode("This is text without any images", TextType.TEXT),
            TextNode(
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
                TextType.TEXT,
            ),
            TextNode("This is text without any images", TextType.TEXT)            
        ])
        self.assertListEqual(
            [
                TextNode("This is text without any images", TextType.TEXT),
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
                TextNode("This is text without any images", TextType.TEXT)
            ],
            new_nodes,
        )


    def test_split_links(self):

        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
            new_nodes,
        )

    def test_text_to_textnodes(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        new_nodes = text_to_textnodes(text)

        self.assertListEqual([
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ], 
        new_nodes)

    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items

  
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )


    def test_block_to_block_type(self):
        test_cases = [
        ("# Head 1", BlockType.HEADING),
        ("## Head 2", BlockType.HEADING),
        ("### Head 3", BlockType.HEADING),
        ("#### Head 4", BlockType.HEADING),
        ("##### Head 5", BlockType.HEADING),
        ("###### Head 6", BlockType.HEADING),
        ("####### wrong head", BlockType.PASSPARAGRAPH),
        ("#wrong head", BlockType.PASSPARAGRAPH),
        ("""This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line""", BlockType.PASSPARAGRAPH),
        (""">This is another paragraph
>This is the same paragraph on a new line""", BlockType.QUOTE),
        (""">This is another paragraph
This is the same paragraph on a new line""", BlockType.PASSPARAGRAPH),
        ("""- This is another paragraph
- This is the same paragraph on a new line""", BlockType.UNORDERED_LIST),
        ("""-This is another paragraph
-This is the same paragraph on a new line""", BlockType.PASSPARAGRAPH),
        ("""1. This is another paragraph
2. This is the same paragraph on a new line
3. This is the same paragraph on a new line""", BlockType.ORDERED_LIST),
        ("""1. This is another paragraph
1. This is the same paragraph on a new line
1. This is the same paragraph on a new line""", BlockType.PASSPARAGRAPH),
("""```    for i in range(len(lines)):
        if lines[i].startswith(f"{i+1}. "):
            k += 1
        else:
            break```""", BlockType.CODE)
        ]

        for test_case in test_cases:
            block_type = block_to_block_type(test_case[0])
            self.assertEqual(block_type, test_case[1])


if __name__ == "__main__":
    unittest.main()