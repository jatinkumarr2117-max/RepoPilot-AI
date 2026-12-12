
from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings


def get_encryption_client() -> Fernet:
    """
    Create a Fernet encryption client.
    """

    if not settings.GITHUB_TOKEN_ENCRYPTION_KEY:
        raise ValueError(
            "GitHub token encryption key is not configured"
        )

    try:
        return Fernet(
            settings.GITHUB_TOKEN_ENCRYPTION_KEY.encode()
        )

    except (ValueError, TypeError) as error:
        raise ValueError(
            "GitHub token encryption key is invalid"
        ) from error


def encrypt_github_token(access_token: str) -> str:
    """
    Encrypt a GitHub access token before database storage.
    """

    if not access_token:
        raise ValueError("GitHub access token is required")

    client = get_encryption_client()

    encrypted_token = client.encrypt(
        access_token.encode()
    )

    return encrypted_token.decode()


def decrypt_github_token(encrypted_token: str) -> str:
    """
    Decrypt a previously encrypted GitHub access token.
    """

    if not encrypted_token:
        raise ValueError("Encrypted token is required")

    client = get_encryption_client()

    try:
        decrypted_token = client.decrypt(
            encrypted_token.encode()
        )

        return decrypted_token.decode()

    except InvalidToken as error:
        raise ValueError(
            "Unable to decrypt GitHub access token"
        ) from error
