# python 3.12 (standard library only)
"""Rewrite the public repository list under each language heading of profile/README.md.
重寫 profile/README.md 各語言標題下的公開 repo 清單。
"""

import json
import os
import sys
import urllib.request

ORG: str = "andy0614-homework"
README: str = "profile/README.md"
PAGE_SIZE: int = 100
# The profile repo itself is not a project. 首頁 repo 本身不是專案。
PROFILE_REPO: str = ".github"
HEADINGS: list[str] = ["### Public repositories", "### 公開的 repo"]


def fetch_page(page: int, token: str) -> list[dict[str, str]]:
	"""Return one page of public repositories. 回傳公開 repo 的一頁。"""
	url: str = (
		"https://api.github.com/orgs/" + ORG + "/repos?type=public&sort=full_name"
		"&per_page=" + str(PAGE_SIZE) + "&page=" + str(page)
	)
	request: urllib.request.Request = urllib.request.Request(url)
	request.add_header("Accept", "application/vnd.github+json")
	if token != "":
		request.add_header("Authorization", "Bearer " + token)
	with urllib.request.urlopen(request, timeout=30) as response:
		return json.load(response)


def build_lines(token: str) -> list[str]:
	"""One markdown line for each public project. 每個公開專案一行 markdown。"""
	lines: list[str] = []
	page: int = 1
	while True:
		items: list[dict[str, str]] = fetch_page(page, token)
		for item in items:
			if item["name"] == PROFILE_REPO:
				continue
			# The description when there is one, otherwise the name.
			# 有說明用說明，沒有就用名稱。
			text: str = item["name"]
			if item["description"]:
				text = item["description"]
			lines.append("- [" + item["name"] + "](" + item["html_url"] + ") — " + text)
		if len(items) < PAGE_SIZE:
			return lines
		page = page + 1


def replace_lists(old: list[str], repos: list[str]) -> list[str]:
	"""Swap the list items that follow each heading. 換掉每個標題後面的清單。"""
	new: list[str] = []
	is_skipping: bool = False
	for line in old:
		if is_skipping and (line == "" or line.startswith("- ")):
			continue
		if is_skipping:
			new.append("")
			is_skipping = False
		new.append(line)
		if line in HEADINGS:
			new.append("")
			for repo in repos:
				new.append(repo)
			is_skipping = True
	# Keep the newline at the end of the file. 保留檔尾換行。
	if is_skipping:
		new.append("")
	return new


def main() -> int:
	repos: list[str] = build_lines(os.environ.get("GITHUB_TOKEN", ""))
	with open(README, encoding="utf-8", newline="") as handle:
		old: list[str] = handle.read().split("\n")
	for heading in HEADINGS:
		if heading not in old:
			sys.stderr.write("[Error] heading not found / 找不到標題: " + heading + "\n")
			return 1
	with open(README, "w", encoding="utf-8", newline="") as handle:
		handle.write("\n".join(replace_lists(old, repos)))
	sys.stdout.write("[Info] public repositories / 公開 repo 數: " + str(len(repos)) + "\n")
	return 0


if __name__ == "__main__":
	sys.exit(main())
