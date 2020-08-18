# check_docs.py
"""Script for checking links in Markdown files."""

import os
import re
import glob
from collections import defaultdict


# Global variables ============================================================

MDREF = re.compile(r"\[.+?\]\((\./.+?)(?:#.+)\)")
MDIMG = re.compile(r"""<img src=["'](\./.+?)["']>""")
MDLINK = re.compile(r"\[(.+?)\]\(([^\.].+?)\)")

SAFELIST = ("Download",
            "Point Traces", "Statistical Features", "Full-domain Animations")

# Tests =======================================================================

def check_file_references_exist(filelist):
    """Make sure that Markdown hyperlink references of the type [text](./file)
    and <img src="./file"> link to existing files.
    """
    for filename in filelist:
        with open(filename, 'r') as infile:
            data = infile.read()

        badrefs = [m for m in MDREF.findall(data)
                                if not os.path.isdir(m)
                                and not os.path.isfile(m)
                                and not os.path.isfile(f"{m}.md")]
        badrefs += [m for m in MDIMG.findall(data) if not os.path.isfile(m)]

        if badrefs:
            raise SyntaxError(f"Bad references in {filename} (missing file)"
                              "\n\t" + '\n\t'.join(badrefs))


def check_author_links_consistent(filelist, safelist=SAFELIST):
    """Make sure that Markdown hyperlink references of the type [text](url)
    link uniquely, e.g., detect the discrepancy between
    [test](www.site1.com) and [test](www.site2.com).
    """
    safelist = list(safelist) + [f"**{s}**" for s in safelist]
    for filename in filelist:
        with open(filename, 'r') as infile:
            data = infile.read()

        links = defaultdict(set)
        for key, value in MDLINK.findall(data):
            links[key].add(value)

        badrefs = [k for k,v in links.items()
                                if k not in safelist and len(v) > 1]
        if badrefs:
            raise SyntaxError(f"Bad references in {filename} (nonunique link)"
                              "\n\t" + '\n\t'.join(badrefs))


def main():
    markdown_files = sorted(glob.glob("*.md"))
    check_author_links_consistent(markdown_files)
    check_file_references_exist(markdown_files)


if __name__ == "__main__":
    main()
