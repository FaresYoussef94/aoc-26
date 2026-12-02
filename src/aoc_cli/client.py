"""HTTP access to adventofcode.com and session token loading."""

import os
import ssl
import urllib.error
import urllib.request
from pathlib import Path

from aoc_cli import AocCliError

BASE_URL = "https://adventofcode.com"
USER_AGENT = "advent_of_code_26 personal cli by faresjoe@amazon.com"
SESSION_ENV_VAR = "AOC_SESSION"
REQUEST_TIMEOUT_SECONDS = 30

# Some Python builds (e.g. mise-installed CPython) have no default CA file configured.
# When the user has not chosen one via SSL_CERT_FILE / SSL_CERT_DIR, use the first system
# bundle that exists. Certificate verification always stays on.
CA_BUNDLE_ENV_VARS = ("SSL_CERT_FILE", "SSL_CERT_DIR")
CA_BUNDLE_CANDIDATE_PATHS: tuple[Path, ...] = (
    Path("/etc/pki/tls/certs/ca-bundle.crt"),
    Path("/etc/ssl/certs/ca-certificates.crt"),
    Path("/etc/ssl/cert.pem"),
    Path("/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem"),
)

MISSING_TOKEN_HELP = (
    "No Advent of Code session token found.\n"
    f"Set the {SESSION_ENV_VAR} environment variable or write the token to ~/.config/aoc/token.\n"
    "To get it: log in at https://adventofcode.com, open browser devtools, and copy the value "
    "of the cookie named 'session' (Application/Storage -> Cookies -> adventofcode.com)."
)


class AdventOfCodeRequestError(AocCliError):
    """A request to adventofcode.com failed in a way we can explain to the user."""


def default_token_file_path() -> Path:
    home_directory = Path.home()
    return home_directory / ".config" / "aoc" / "token"


def load_session_token(token_file_path: Path | None = None) -> str:
    """Return the session token from AOC_SESSION, else from the token file."""
    environment_token = os.environ.get(SESSION_ENV_VAR, "")
    stripped_environment_token = environment_token.strip()
    if stripped_environment_token:
        return stripped_environment_token

    if token_file_path is None:
        token_file_path = default_token_file_path()
    if token_file_path.is_file():
        file_contents = token_file_path.read_text()
        stripped_file_token = file_contents.strip()
        if stripped_file_token:
            return stripped_file_token

    raise AocCliError(MISSING_TOKEN_HELP)


def find_system_ca_bundle() -> Path | None:
    for candidate_path in CA_BUNDLE_CANDIDATE_PATHS:
        if candidate_path.is_file():
            return candidate_path
    return None


def build_ssl_context() -> ssl.SSLContext:
    """Return a verifying SSL context, falling back to a system CA bundle when needed."""
    for environment_variable_name in CA_BUNDLE_ENV_VARS:
        if os.environ.get(environment_variable_name):
            return ssl.create_default_context()

    system_ca_bundle_path = find_system_ca_bundle()
    if system_ca_bundle_path is None:
        return ssl.create_default_context()
    ca_bundle_file_text = str(system_ca_bundle_path)
    return ssl.create_default_context(cafile=ca_bundle_file_text)


def describe_http_error(status_code: int, url: str) -> str:
    if status_code == 404:
        return f"{url} returned 404: the puzzle is not unlocked yet (or the year/day is wrong)."
    if status_code in (400, 500):
        return (
            f"{url} returned {status_code}: the session token is probably invalid or expired. "
            "Log in again and copy a fresh 'session' cookie."
        )
    return f"{url} returned HTTP {status_code}."


def fetch_url_text(url: str, session_token: str) -> str:
    request_headers = {
        "Cookie": f"session={session_token}",
        "User-Agent": USER_AGENT,
    }
    request = urllib.request.Request(url, headers=request_headers)
    ssl_context = build_ssl_context()
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS, context=ssl_context) as response:
            body_bytes = response.read()
    except urllib.error.HTTPError as http_error:
        error_message = describe_http_error(http_error.code, url)
        raise AdventOfCodeRequestError(error_message) from None
    except urllib.error.URLError as url_error:
        raise AdventOfCodeRequestError(f"Could not reach {url}: {url_error.reason}") from None
    return body_bytes.decode("utf-8")


def fetch_puzzle_page(year: int, day: int, session_token: str) -> str:
    page_url = f"{BASE_URL}/{year}/day/{day}"
    return fetch_url_text(page_url, session_token)


def fetch_puzzle_input(year: int, day: int, session_token: str) -> str:
    input_url = f"{BASE_URL}/{year}/day/{day}/input"
    return fetch_url_text(input_url, session_token)
