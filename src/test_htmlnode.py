import unittest

from htmlnode import (
    HTMLNode, 
    LeafNode, 
    ParentNode, 
    text_node_to_html_node, 
    markdown_to_html_node
)
from textnode import TextNode, TextType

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

    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_simple_text(self):
        node = LeafNode(None, "Hello, world!")
        self.assertEqual(node.to_html(), "Hello, world!")

    def test_leaf_without_value(self):
        node = LeafNode("p", None)

        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(node.to_html(), '<a href="https://www.google.com">Click me!</a>')


    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_parentnode_without_tag(self):
        child_node = LeafNode("b", "grandchild")
        node = ParentNode(None, [child_node])

        with self.assertRaises(ValueError):
            node.to_html()

    def test_parentnode_without_children(self):
        node = ParentNode("p", [])

        with self.assertRaisesRegex(ValueError, "No children"):
            node.to_html()

    def test_complex_html(self):

        node = ParentNode("p", [
            LeafNode(None, "Some text"),
            ParentNode("span", [
               ParentNode("a", [
                   LeafNode(None, "Click me!")
               ], {"href": "https://www.google.com"}) 
            ], {"class": "text-bold", "id": 123}),
            LeafNode(None, "Next text"),
        ])

        self.assertEqual(node.to_html(), '<p>Some text<span class="text-bold" id="123"><a href="https://www.google.com">Click me!</a></span>Next text</p>')


    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold(self):
        node = TextNode("This is a bold text node", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "This is a bold text node")

    def test_italic(self):
        node = TextNode("This is a italic text node", TextType.ITALIC)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "i")
        self.assertEqual(html_node.value, "This is a italic text node")

    def test_code(self):
        node = TextNode("This is a code node", TextType.CODE)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "This is a code node")

    def test_link(self):
        node = TextNode("This is a link node", TextType.LINK, "https://google.com")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "This is a link node")
        self.assertDictEqual(html_node.props, {"href": "https://google.com"})
    
    def test_image(self):
        node = TextNode("This is a image node", TextType.IMAGE, "/image.jpg")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertDictEqual(html_node.props, {"src": "/image.jpg", "alt": "This is a image node"})


    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()

        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )


    def test_paragraphs(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()

        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph\ntext in a p\ntag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )


    def test_heading(self):
        md = """
# This is text that _should_ remain

### the **same** even with inline stuff
"""

        node = markdown_to_html_node(md)
        html = node.to_html()

        self.assertEqual(
            html,
            "<div><h1>This is text that <i>should</i> remain</h1><h3>the <b>same</b> even with inline stuff</h3></div>",
        )


    def test_quote(self):
        md = """
> This is **bolded** paragraph
> text in a p
> tag here
> This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()

        self.assertEqual(
            html,
            "<div><blockquote>This is <b>bolded</b> paragraph\ntext in a p\ntag here\nThis is another paragraph with <i>italic</i> text and <code>code</code> here</blockquote></div>",
        )


    def test_ordered_list(self):
        md = """
1. This is **bolded** paragraph
2. text in a p
3. tag here
4. This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()

        self.assertEqual(
            html,
            "<div><ol><li>This is <b>bolded</b> paragraph</li><li>text in a p</li><li>tag here</li><li>This is another paragraph with <i>italic</i> text and <code>code</code> here</li></ol></div>",
        )

    def test_unordered_list(self):
        md = """
- This is **bolded** paragraph
- text in a p
- tag here
- This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()

        self.assertEqual(
            html,
            "<div><ul><li>This is <b>bolded</b> paragraph</li><li>text in a p</li><li>tag here</li><li>This is another paragraph with <i>italic</i> text and <code>code</code> here</li></ul></div>",
        )

if __name__ == "__main__":
    unittest.main()