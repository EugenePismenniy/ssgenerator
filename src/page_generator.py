
def extract_title(markdown):

    for line in markdown.split("\n"):
        if line.startswith("# "):
            title = line[2:].strip()
            if len(title) > 0:
                return title

    raise Exception("No title found")