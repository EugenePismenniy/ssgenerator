from file_utils import replace_files
from page_generator import generate_page

def main():

    replace_files("static", "public")
    generate_page('content/index.md', "template.html", "public/index.html")

main()