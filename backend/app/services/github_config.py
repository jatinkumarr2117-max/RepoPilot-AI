
GITHUB_API_BASE_URL = "https://api.github.com"

GITHUB_API_VERSION = "2022-11-28"

GITHUB_DEFAULT_HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": GITHUB_API_VERSION,
}

GITHUB_REQUIRED_SCOPES = [
    "read:user",
    "user:email",
    "repo",
]
