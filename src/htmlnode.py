
from textnode import TextType

class HTMLNode:
    
    def __init__(self, tag = None, value = None, children = None, props = None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self):
        raise NotImplementedError()
    
    def props_to_html(self):
        if self.props is None or len(self.props) == 0:
            return ""
        
        space = ""
        props_line = ""
        for name in self.props:
            props_line += f'{space}{name}="{self.props[name]}"'
            space = " "

        return props_line
    
    def __repr__(self):
        return f"HTMLNode({self.tag}, {self.value}, {self.children}, {self.props})"


class LeafNode (HTMLNode):
    
    def __init__(self, tag, value, props=None):
        super().__init__(tag, value, None, props)

    def to_html(self):

        if self.value is None:
            raise ValueError()
        
        if self.tag is None:
            return self.value

        props = self.props_to_html()

        return f"<{self.tag}{' ' if props != '' else ''}{props}>{self.value}</{self.tag}>"


class ParentNode (HTMLNode):
    
    def __init__(self, tag, children, props=None):
        super().__init__(tag, None, children, props)

    def to_html(self):

        if self.tag is None or self.tag == "":
            raise ValueError()
        
        if self.children is None or len(self.children) == 0:
            raise ValueError("No children")
        
        props = self.props_to_html()

        html = f"<{self.tag}{' ' if props != '' else ''}{props}>"

        for ch in self.children:
            html += ch.to_html()

        html += f"</{self.tag}>"

        return html


def text_node_to_html_node(text_node):

    if text_node.text_type == TextType.TEXT:
        return LeafNode(None, text_node.text)

    if text_node.text_type == TextType.BOLD:
        return LeafNode("b", text_node.text)

    if text_node.text_type == TextType.ITALIC:
        return LeafNode("i", text_node.text)
    
    if text_node.text_type == TextType.CODE:
        return LeafNode("code", text_node.text)

    if text_node.text_type == TextType.LINK:
        return LeafNode("a", text_node.text, {"href": text_node.url})

    if text_node.text_type == TextType.IMAGE:
        return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})

    raise Exception()