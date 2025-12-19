
from textnode import TextType

from textnode import (
    BlockType,
    markdown_to_blocks,
    block_to_block_type,
    text_to_textnodes
)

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


def markdown_to_html_node(markdown):

    blocks = markdown_to_blocks(markdown)
    children = []

    for block in blocks:

        block_type = block_to_block_type(block)

        if block_type == BlockType.CODE:
            children.append(ParentNode("pre", [
                LeafNode("code", block[3:-3].lstrip())    
            ]))
        
        if block_type == BlockType.PASSPARAGRAPH:

            children.append(ParentNode("p", 
                list(map(text_node_to_html_node, text_to_textnodes(block.strip())))
            ))

        if block_type == BlockType.HEADING:

            i = block.index(' ')
            children.append(ParentNode(f"h{len(block[:i])}", 
                list(map(text_node_to_html_node, text_to_textnodes(block[i+1:].strip())))
            ))

        if block_type == BlockType.QUOTE:

            text = "\n".join(map(lambda l: l[2:], block.split("\n")))

            children.append(ParentNode("blockquote", 
                list(map(text_node_to_html_node, text_to_textnodes(text)))
            ))


        if block_type == BlockType.ORDERED_LIST:

            c = list(map(
                lambda tn: ParentNode("li", list(map(text_node_to_html_node, tn))),
                map(
                    text_to_textnodes, 
                    map(lambda l: l[l.index(". ")+2:] , block.split("\n"))
                )
            ))

            children.append(ParentNode("ol", c))

        if block_type == BlockType.UNORDERED_LIST:
            c = list(map(
                lambda tn: ParentNode("li", list(map(text_node_to_html_node, tn))),
                map(
                    text_to_textnodes, 
                    map(lambda l: l[2:] , block.split("\n"))
                )
            ))

            children.append(ParentNode("ul", c))


    return ParentNode("div", children)
    