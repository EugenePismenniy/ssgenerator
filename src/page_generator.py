import os
from htmlnode import markdown_to_html_node

def extract_title(markdown):

    for line in markdown.split("\n"):
        if line.startswith("# "):
            title = line[2:].strip()
            if len(title) > 0:
                return title

    raise Exception("No title found")


def generate_page(from_path, template_path, dest_path):
    
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    
    with open(file=from_path, mode="r") as f:
        markdown = f.read()

    with open(file=template_path, mode="r") as f:
        template = f.read()

    html_node = markdown_to_html_node(markdown)

    html = html_node.to_html()

    page_title = extract_title(markdown)

    page = template.replace("{{ Title }}", page_title).replace("{{ Content }}", html)

    dest_path_dir = os.path.dirname(dest_path)
    if dest_path_dir != '':
        os.makedirs(name=dest_path_dir, exist_ok=True)
    
    with open(file=dest_path, mode="w") as f:
        f.write(page)


