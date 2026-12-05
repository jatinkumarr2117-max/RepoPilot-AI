
from github import Auth, Github
from github.GithubException import GithubException


def get_github_client(access_token: str) -> Github:
    """
    Create an authenticated GitHub API client
    for an individual user's access token.
    """

    if not access_token or not access_token.strip():
        raise ValueError("GitHub access token is required")

    auth = Auth.Token(access_token)

    return Github(auth=auth)


def verify_github_connection(access_token: str) -> dict:
    """
    Verify the user's GitHub credentials
    and retrieve basic account information.
    """

    client = get_github_client(access_token)

    try:
        user = client.get_user()

        return {
            "connected": True,
            "username": user.login,
            "name": user.name,
            "profile_url": user.html_url,
        }

    except GithubException:
        raise ValueError(
            "Unable to authenticate with GitHub"
        )

    finally:
        client.close()
