from enum import Enum
import re

class BlockType(Enum):
    PASSPARAGRAPH = "passparagraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"

class TextNode:
    def __init__(self, text, text_type, url = None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        return (
            isinstance(other, TextNode) and 
            self.text == other.text and 
            self.text_type == other.text_type and 
            self.url == other.url
            )

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"
    

def split_nodes_delimiter(old_nodes, delimiter, text_type):

    new_nodes = []

    for old_node in old_nodes:

        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue

        parts = old_node.text.split(delimiter)

        if len(parts) % 2 == 0:
            raise ValueError("a matching closing delimiter is not found")
        
        for i in range(len(parts)):
            part = parts[i] 
            if part == "":
                continue

            if i % 2 == 0:
                new_nodes.append(TextNode(part, TextType.TEXT))
            else:
                new_nodes.append(TextNode(part, text_type))
                
            

    return new_nodes


def extract_markdown_images(text):
    return re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)

def extract_markdown_links(text):
    return re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)

def split_nodes_object(old_nodes, text_type, extractor, md_obj_creator):
    
    new_nodes = []

    for old_node in old_nodes:

        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue

        tuples = extractor(old_node.text)
        if len(tuples) == 0:
            new_nodes.append(old_node)
            continue

        text = old_node.text

        for (md_text, md_link) in tuples:

            md_obj = md_obj_creator(md_text, md_link)

            sections = text.split(md_obj, 1)

            if sections[0] != '':
                new_nodes.append(TextNode(sections[0], TextType.TEXT))
            
            if len(sections) == 1:
                break

            new_nodes.append(TextNode(md_text, text_type, md_link))
            text = sections[1]

        if text != '':
            new_nodes.append(TextNode(text, TextType.TEXT))

    return new_nodes

def split_nodes_image(old_nodes):
    return split_nodes_object(
        old_nodes, 
        TextType.IMAGE, 
        extract_markdown_images, 
        lambda text, link: f"![{text}]({link})"
    )

def split_nodes_link(old_nodes):
    return split_nodes_object(
        old_nodes, 
        TextType.LINK, 
        extract_markdown_links, 
        lambda text, link: f"[{text}]({link})"
    )

def text_to_textnodes(text):

    nodes = [TextNode(text, TextType.TEXT)]

    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)

    return nodes

def markdown_to_blocks(markdown):
    return list(
        filter( 
            lambda b: b != '', 
            map(
                lambda b: b.strip(), 
                markdown.split("\n\n")
            )
        )
    )

def block_to_block_type(text):

    if (text.startswith("# ") or text.startswith("## ") or text.startswith("### ") or 
        text.startswith("#### ") or text.startswith("##### ") or text.startswith("###### ")):
        return BlockType.HEADING
    
    if (text.startswith("```") and text.endswith("```")):
        return BlockType.CODE
    
    lines = text.split("\n")
    if len(list(filter(lambda l: l.startswith(">") ,lines))) == len(lines):
        return BlockType.QUOTE

    if len(list(filter(lambda l: l.startswith("- ") ,lines))) == len(lines):
        return BlockType.UNORDERED_LIST
    
    k = 0
    for i in range(len(lines)):
        if lines[i].startswith(f"{i+1}. "):
            k += 1
        else:
            break
    
    if k == len(lines):
        return BlockType.ORDERED_LIST


    return BlockType.PASSPARAGRAPH