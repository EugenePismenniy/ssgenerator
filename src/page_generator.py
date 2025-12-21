import os, shutil
from htmlnode import markdown_to_html_node

def extract_title(markdown):

    for line in markdown.split("\n"):
        if line.startswith("# "):
            title = line[2:].strip()
            if len(title) > 0:
                return title

    raise Exception("No title found")


def generate_page(from_path, template_path, dest_path, basepath):
    
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    
    with open(file=from_path, mode="r") as f:
        markdown = f.read()

    with open(file=template_path, mode="r") as f:
        template = f.read()

    html_node = markdown_to_html_node(markdown)

    html = html_node.to_html()

    page_title = extract_title(markdown)

    page = template.replace("{{ Title }}", page_title)
    page = page.replace("{{ Content }}", html)
    page = page.replace('href="/', f'href="{basepath}')
    page = page.replace('src="/', f'src="{basepath}')
    

    dest_path_dir = os.path.dirname(dest_path)
    if dest_path_dir != '':
        os.makedirs(name=dest_path_dir, exist_ok=True)
    
    with open(file=dest_path, mode="w") as f:
        f.write(page)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):

    for f in os.listdir(dir_path_content):

        f1 = os.path.join(dir_path_content, f)
        f2 = os.path.join(dest_dir_path, f)

        if os.path.isfile(f1) and f1.endswith(".md"):
            f2 = f"{f2[:-3]}.html"
            generate_page(f1, template_path, f2, basepath)
        elif os.path.isdir(f1):
            generate_pages_recursive(f1, template_path, f2, basepath)
