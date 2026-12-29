import json
import os
import re
import urllib.error
import urllib.request

USERNAME = "alessiomodonesi"
README_PATH = "README.md"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
FALLBACK_DESC = "*No description provided.*"


def fetch_description(repo_name: str) -> str:
    url = f"https://api.github.com/repos/{USERNAME}/{repo_name}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-readme-sync",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
            desc = data.get("description")
            return desc.strip() if isinstance(desc, str) and desc.strip() else FALLBACK_DESC
    except urllib.error.HTTPError as e:
        print(f"[FALLBACK] {repo_name}: HTTP {e.code}")
        return FALLBACK_DESC
    except Exception as e:
        print(f"[FALLBACK] {repo_name}: {e}")
        return FALLBACK_DESC


def main() -> None:
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Gestisce sia tag vuoti sia tag già popolati
    pattern = re.compile(
        r"(<!-- DESC:([^:\s]+):START -->\n)(.*?)(<!-- DESC:\2:END -->)",
        re.DOTALL,
    )

    updated_count = 0

    def replacer(match: re.Match) -> str:
        nonlocal updated_count
        start_tag, repo_name, current_block, end_tag = match.groups()
        remote_desc = fetch_description(repo_name)
        new_block = f"- {remote_desc}\n"

        if new_block != current_block:
            updated_count += 1
            print(f"[UPDATE] {repo_name}")
        return f"{start_tag}{new_block}{end_tag}"

    new_content = pattern.sub(replacer, content)

    if new_content != content:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"Fatto: {updated_count} descrizioni aggiornate.")
    else:
        print("Nessuna modifica necessaria.")


if __name__ == "__main__":
    main()