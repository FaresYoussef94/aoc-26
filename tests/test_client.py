import io
import ssl
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from aoc_cli import AocCliError
from aoc_cli import client
from aoc_cli.client import AdventOfCodeRequestError, fetch_puzzle_input, fetch_puzzle_page, load_session_token


class FakeResponse(io.BytesIO):
    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *exception_details: object) -> None:
        self.close()


def test_fetch_puzzle_input_sends_cookie_and_user_agent(monkeypatch: pytest.MonkeyPatch) -> None:
    captured_requests: list[urllib.request.Request] = []
    captured_contexts: list[ssl.SSLContext | None] = []

    def fake_urlopen(
        request: urllib.request.Request, timeout: float, context: ssl.SSLContext | None = None
    ) -> FakeResponse:
        captured_requests.append(request)
        captured_contexts.append(context)
        return FakeResponse(b"1\n2\n")

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    input_text = fetch_puzzle_input(2026, 5, "secret-token")

    assert input_text == "1\n2\n"
    sent_request = captured_requests[0]
    assert sent_request.full_url == "https://adventofcode.com/2026/day/5/input"
    assert sent_request.get_header("Cookie") == "session=secret-token"
    assert sent_request.get_header("User-agent") == client.USER_AGENT
    sent_context = captured_contexts[0]
    assert isinstance(sent_context, ssl.SSLContext)
    assert sent_context.verify_mode == ssl.CERT_REQUIRED


@pytest.mark.parametrize(
    ("status_code", "expected_message"),
    [(404, "not unlocked"), (400, "invalid or expired"), (500, "invalid or expired")],
)
def test_http_errors_map_to_friendly_error(
    monkeypatch: pytest.MonkeyPatch, status_code: int, expected_message: str
) -> None:
    def fake_urlopen(
        request: urllib.request.Request, timeout: float, context: ssl.SSLContext | None = None
    ) -> FakeResponse:
        raise urllib.error.HTTPError(request.full_url, status_code, "error", None, None)

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(AdventOfCodeRequestError, match=expected_message) as raised_error:
        fetch_puzzle_page(2026, 1, "secret-token")
    error_text = str(raised_error.value)
    assert "secret-token" not in error_text


def test_load_session_token_prefers_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    token_file_path = tmp_path / "token"
    token_file_path.write_text("file-token\n")
    monkeypatch.setenv("AOC_SESSION", "  env-token \n")
    session_token = load_session_token(token_file_path)
    assert session_token == "env-token"


def test_load_session_token_reads_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    token_file_path = tmp_path / "token"
    token_file_path.write_text("\n file-token \n")
    monkeypatch.delenv("AOC_SESSION", raising=False)
    session_token = load_session_token(token_file_path)
    assert session_token == "file-token"


def test_load_session_token_default_path_is_under_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    token_directory = tmp_path / ".config" / "aoc"
    token_directory.mkdir(parents=True)
    token_file_path = token_directory / "token"
    token_file_path.write_text("home-token")
    monkeypatch.delenv("AOC_SESSION", raising=False)
    home_directory_text = str(tmp_path)
    monkeypatch.setenv("HOME", home_directory_text)
    session_token = load_session_token()
    assert session_token == "home-token"


def test_load_session_token_missing_explains_how_to_get_it(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("AOC_SESSION", raising=False)
    missing_token_path = tmp_path / "missing"
    with pytest.raises(AocCliError, match="cookie named 'session'"):
        load_session_token(missing_token_path)


class CreateDefaultContextRecorder:
    """Stands in for ssl.create_default_context and records the cafile it was given."""

    def __init__(self) -> None:
        self.recorded_cafiles: list[str | None] = []

    def __call__(self, cafile: str | None = None) -> str:
        self.recorded_cafiles.append(cafile)
        return "fake-context"


@pytest.fixture
def context_recorder(monkeypatch: pytest.MonkeyPatch) -> CreateDefaultContextRecorder:
    recorder = CreateDefaultContextRecorder()
    monkeypatch.setattr(ssl, "create_default_context", recorder)
    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    monkeypatch.delenv("SSL_CERT_DIR", raising=False)
    return recorder


@pytest.mark.parametrize("environment_variable_name", ["SSL_CERT_FILE", "SSL_CERT_DIR"])
def test_build_ssl_context_respects_user_ca_environment(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    context_recorder: CreateDefaultContextRecorder,
    environment_variable_name: str,
) -> None:
    existing_bundle_path = tmp_path / "bundle.pem"
    existing_bundle_path.write_text("bundle")
    monkeypatch.setattr(client, "CA_BUNDLE_CANDIDATE_PATHS", (existing_bundle_path,))
    monkeypatch.setenv(environment_variable_name, "/user/chosen/path")

    ssl_context = client.build_ssl_context()

    assert ssl_context == "fake-context"
    assert context_recorder.recorded_cafiles == [None]


def test_build_ssl_context_uses_first_existing_candidate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, context_recorder: CreateDefaultContextRecorder
) -> None:
    missing_bundle_path = tmp_path / "missing.pem"
    first_existing_bundle_path = tmp_path / "first.pem"
    first_existing_bundle_path.write_text("first")
    second_existing_bundle_path = tmp_path / "second.pem"
    second_existing_bundle_path.write_text("second")
    candidate_paths = (missing_bundle_path, first_existing_bundle_path, second_existing_bundle_path)
    monkeypatch.setattr(client, "CA_BUNDLE_CANDIDATE_PATHS", candidate_paths)

    client.build_ssl_context()

    expected_cafile = str(first_existing_bundle_path)
    assert context_recorder.recorded_cafiles == [expected_cafile]


def test_build_ssl_context_falls_back_to_default_when_no_candidate_exists(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, context_recorder: CreateDefaultContextRecorder
) -> None:
    missing_bundle_path = tmp_path / "missing.pem"
    monkeypatch.setattr(client, "CA_BUNDLE_CANDIDATE_PATHS", (missing_bundle_path,))

    client.build_ssl_context()

    assert context_recorder.recorded_cafiles == [None]
