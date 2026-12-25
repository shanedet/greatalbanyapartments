"""
Publish the built site/ to GitHub Pages (gh-pages branch).

GitHub Pages serves this repo under /greatalbanyapartments/, but the site
is written with root-absolute URLs for the eventual real domain. This
script copies site/, rewrites every root-absolute URL to a relative one
(../ on deeper pages), and commits the result to the gh-pages branch via a
temporary worktree.

Run:  python publish_pages.py
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
BRANCH = "gh-pages"


def rewrite(text: str, prefix: str) -> str:
    # href="/x" / src="/x" / url('/x') -> relative; skip protocol-relative //
    return re.sub(r"(?P<q>['\"])/(?!/)", r"\g<q>" + prefix, text)


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="gap-pages-"))
    out = tmp / "site"
    shutil.copytree(SITE, out)

    for f in list(out.rglob("*.html")) + list(out.rglob("*.css")):
        depth = len(f.relative_to(out).parts) - 1
        prefix = "../" * depth
        f.write_text(rewrite(f.read_text(encoding="utf-8"), prefix), encoding="utf-8")

    # Worktree on the gh-pages branch
    wt = tmp / "wt"
    subprocess.run(["git", "-C", str(ROOT), "worktree", "add", "--force",
                    str(wt), BRANCH], check=True, capture_output=True)
    try:
        # Clear and fill the worktree — Pages branch root must BE the site root
        for p in wt.iterdir():
            if p.name == ".git":
                continue
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()
        shutil.copytree(out, wt, dirs_exist_ok=True)
        subprocess.run(["git", "-C", str(wt), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(wt), "commit", "-m",
                        "Publish site (subpath-relative URLs)"],
                       capture_output=True, text=True)
        subprocess.run(["git", "-C", str(ROOT), "push", "--force",
                        "origin", BRANCH], check=True)
        print("Pushed", BRANCH)
    finally:
        subprocess.run(["git", "-C", str(ROOT), "worktree", "remove",
                       "--force", str(wt)], capture_output=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())