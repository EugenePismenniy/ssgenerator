import sys
from file_utils import replace_files
from page_generator import generate_pages_recursive

def main():

    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"

    replace_files("static", "public")
    generate_pages_recursive("content", "template.html", "public", basepath)


main()