from file_utils import replace_files
from page_generator import generate_pages_recursive

def main():

    replace_files("static", "public")
    generate_pages_recursive("content", "template.html", "public")

main()