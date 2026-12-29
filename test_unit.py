from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests
from click.testing import CliRunner

import get_rss


def test_get_rss_uses_inference_client_and_existing_tools(monkeypatch):
    model = Mock()
    model_factory = Mock(return_value=model)
    agent = Mock()
    agent.run.return_value = SimpleNamespace(content="https://example.org/feed.xml")
    agent_factory = Mock(return_value=agent)
    monkeypatch.setattr(get_rss, "InferenceClientModel", model_factory)
    monkeypatch.setattr(get_rss, "CodeAgent", agent_factory)

    assert get_rss.get_rss("https://example.org", "test-model") == "https://example.org/feed.xml"
    model_factory.assert_called_once_with(model_id="test-model")
    assert agent_factory.call_args.kwargs["model"] is model
    assert agent_factory.call_args.kwargs["tools"] == [get_rss.download_website, get_rss.url_exists]
    assert "https://example.org" in agent.run.call_args.args[0]


def test_get_rss_accepts_plain_string_result(monkeypatch):
    agent = Mock()
    agent.run.return_value = "https://example.org/feed.xml"
    monkeypatch.setattr(get_rss, "InferenceClientModel", Mock())
    monkeypatch.setattr(get_rss, "CodeAgent", Mock(return_value=agent))
    assert get_rss.get_rss("https://example.org", "test-model") == "https://example.org/feed.xml"


@pytest.mark.parametrize("status, expected", [(200, True), (302, True), (404, False), (500, False)])
def test_url_exists(monkeypatch, status, expected):
    head = Mock(return_value=SimpleNamespace(status_code=status))
    monkeypatch.setattr(get_rss.requests, "head", head)
    assert get_rss.url_exists("https://example.org") is expected
    head.assert_called_once_with("https://example.org", allow_redirects=True, timeout=2)


def test_url_exists_handles_network_failure(monkeypatch):
    monkeypatch.setattr(get_rss.requests, "head", Mock(side_effect=requests.RequestException))
    assert get_rss.url_exists("https://example.org") is False


def test_download_website_delegates_to_browser(monkeypatch):
    monkeypatch.setattr(get_rss.get_site, "get_html", Mock(return_value="<html>RSS</html>"))
    assert get_rss.download_website("https://example.org") == "<html>RSS</html>"


def test_cli_model_option(monkeypatch):
    find = Mock(return_value="https://example.org/feed.xml")
    monkeypatch.setattr(get_rss, "get_rss", find)
    result = CliRunner().invoke(get_rss.main, ["https://example.org", "--model", "test-model"])
    assert result.exit_code == 0, result.output
    assert result.output == "rss-url: https://example.org/feed.xml\n"
    find.assert_called_once_with("https://example.org", "test-model")


def test_current_smolagents_api_can_construct_agent():
    # Construction validates tool schemas without making a model request.
    agent = get_rss.CodeAgent(
        tools=[get_rss.download_website, get_rss.url_exists],
        model=get_rss.InferenceClientModel(model_id="meta-llama/Llama-3.3-70B-Instruct"),
        additional_authorized_imports=["bs4", "requests", "playwright", "urllib"],
    )
    assert "download_website" in agent.tools
    assert "url_exists" in agent.tools


@pytest.mark.parametrize("version", [(3, 10, 16), (3, 11, 11)])
def test_cli_rejects_unsupported_python_before_loading_dependencies(monkeypatch, version):
    import runpy
    import sys
    from pathlib import Path

    with monkeypatch.context() as patch:
        patch.setattr(sys, "version_info", version)
        with pytest.raises(SystemExit, match="requires Python 3.12 or newer"):
            runpy.run_path(str(Path(get_rss.__file__)))
