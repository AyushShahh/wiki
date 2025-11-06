import re

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage


def list_entries():
    """
    Returns a list of all names of encyclopedia entries.
    """
    _, filenames = default_storage.listdir("entries")
    return list(sorted(re.sub(r"\.md$", "", filename)
                for filename in filenames if filename.endswith(".md")))


def save_entry(title, content):
    """
    Saves an encyclopedia entry, given its title and Markdown
    content. If an existing entry with the same title already exists,
    it is replaced.
    """
    filename = f"entries/{title}.md"
    if default_storage.exists(filename):
        default_storage.delete(filename)
    default_storage.save(filename, ContentFile(content))


def get_entry(title):
    """
    Retrieves an encyclopedia entry by its title. If no such
    entry exists, the function returns None.
    """
    try:
        f = default_storage.open(f"entries/{title}.md")
        return f.read().decode("utf-8")
    except FileNotFoundError:
        return None


def md2html(content):
    # headings
    for i in range(6, 0, -1):
        heading = re.compile(r"#{" + str(i) + r"}\s([^#\n]+)\n")
        content = heading.sub(lambda h: f"<h{i}>{h.group(1)}</h{i}>{'<hr>' if i < 3 else ''}", content)

    # bold
    bold = re.compile(r"(\*\*(?!\s)(.*?[^\s])\*\*)|(__(?!\s)(.*?[^\s])__)")
    content = bold.sub(lambda b: f"<b>{b.group(2) if b.group(2) else b.group(4)}</b>", content)

    # unordered lists
    ul = re.compile(r"((?:(?:\*|-)\s.*\n)+)")
    content = ul.sub(lambda u: f"<ul>{u.group(1)}</ul>", content)

    # list items
    li = re.compile(r"((?:\*|-)\s(.*))\n")
    content = li.sub(lambda l: f"<li>{l.group(2)}</li>", content)

    ## paragraphs
    content = content.replace("\r\n\r\n", '<br><br>').replace("\n\n", "<br><br>").replace("\r\n<h", "<br><br><h").replace("\n<h", "<br><br><h")
    
    # links
    link = re.compile(r"\[(.*?)\]\(([\w\-\+=\.\:&\?/\#@^\s]+)\)")
    content = link.sub(lambda l: f"<a href='{l.group(2)}'>{l.group(1) if l.group(1) else l.group(2)}</a>", content)

    # italic
    italic = re.compile(r"(\*(?!\s)(.*?[^\s])\*)|(_(?!\s)(.*?[^\s])_)")
    content = italic.sub(lambda i: f"<i>{i.group(2) if i.group(2) else i.group(4)}</i>", content)

    return content