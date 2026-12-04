import pytest
from django import VERSION as DJANGO_VERSION

from django_settings_env import Env
from django_settings_env.plugin import plugin_mailer
from django_settings_env.plugin.plugin_email import EMAIL_SCHEMES
from django_settings_env.plugin.plugin_mailer import MailerPlugin

requires_django_61 = pytest.mark.skipif(
    DJANGO_VERSION < (6, 1), reason="MAILERS requires Django 6.1"
)


@pytest.fixture
def mailer_plugin(monkeypatch):
    # plugin behaviour is independent of the installed Django version
    monkeypatch.setattr(plugin_mailer, "DJANGO_VERSION", (6, 1))
    return MailerPlugin()


@pytest.mark.parametrize(
    ("url", "options"),
    [
        (
            "smtp://user:pass@mail.example.com",
            {"host": "mail.example.com", "port": 25},
        ),
        (
            "smtps://user:pass@mail.example.com",
            {"host": "mail.example.com", "port": 587, "use_tls": True},
        ),
        (
            "smtp+tls://user:pass@mail.example.com",
            {"host": "mail.example.com", "port": 587, "use_tls": True},
        ),
        (
            "smtp+ssl://user:pass@mail.example.com",
            {"host": "mail.example.com", "port": 465, "use_ssl": True},
        ),
    ],
)
def test_mailer_smtp_schemes(mailer_plugin, url, options):
    config = mailer_plugin.get_backend(url)

    assert config == {
        "BACKEND": EMAIL_SCHEMES["smtp"],
        "OPTIONS": {"username": "user", "password": "pass", **options},
    }


def test_mailer_smtp_defaults_and_custom_port(mailer_plugin):
    assert mailer_plugin.get_backend("smtp://")["OPTIONS"] == {
        "host": "localhost",
        "port": 25,
    }
    assert mailer_plugin.get_backend("smtp://localhost:2525")["OPTIONS"]["port"] == 2525


def test_mailer_query_options_are_converted(mailer_plugin):
    config = mailer_plugin.get_backend(
        "smtps://mail.example.com/?timeout=10&use_tls=false&use_ssl=yes"
        "&fail_silently=true&ssl_certfile=/etc/cert.pem"
    )

    assert config["OPTIONS"] == {
        "host": "mail.example.com",
        "port": 587,
        "timeout": 10,
        "use_tls": False,
        "use_ssl": True,
        "fail_silently": True,
        "ssl_certfile": "/etc/cert.pem",
    }


def test_mailer_filemail_sets_only_file_path(mailer_plugin):
    config = mailer_plugin.get_backend("filemail:///tmp/app-messages")

    assert config == {
        "BACKEND": EMAIL_SCHEMES["filemail"],
        "OPTIONS": {"file_path": "tmp/app-messages"},
    }


@pytest.mark.parametrize(
    "scheme", ["consolemail", "memorymail", "dummymail", "amazonses", "amazon-ses"]
)
def test_mailer_non_smtp_schemes_omit_empty_options(mailer_plugin, scheme):
    assert mailer_plugin.get_backend(f"{scheme}://localhost") == {
        "BACKEND": EMAIL_SCHEMES[scheme]
    }


def test_mailer_non_smtp_scheme_keeps_query_options(mailer_plugin):
    config = mailer_plugin.get_backend("consolemail://?fail_silently=1")

    assert config == {
        "BACKEND": EMAIL_SCHEMES["consolemail"],
        "OPTIONS": {"fail_silently": True},
    }


def test_mailer_backend_override(mailer_plugin):
    config = mailer_plugin.get_backend("smtp://localhost", backend="custom.Backend")

    assert config["BACKEND"] == "custom.Backend"


@pytest.mark.parametrize(
    ("url", "match"),
    [
        ("unknown://localhost", "Unknown mailer scheme: unknown"),
        ("://localhost", "Missing mailer scheme or url parse error"),
    ],
)
def test_mailer_rejects_unknown_or_missing_schemes(mailer_plugin, url, match):
    with pytest.raises(ValueError, match=match):
        mailer_plugin.get_backend(url)


def test_mailer_requires_django_61(monkeypatch):
    monkeypatch.setattr(plugin_mailer, "DJANGO_VERSION", (6, 0, 7))

    with pytest.raises(ValueError, match="mailer_url requires Django 6.1 or later"):
        MailerPlugin().get_backend("smtp://localhost")


def test_env_mailer_url_reads_mailer_url(mailer_plugin):
    env = Env(
        readenv=False,
        environ={
            "MAILER_URL": "smtp+ssl://mail.example.com",
            "BULK_MAILER_URL": "memorymail://",
        },
    )

    assert env.mailer_url()["OPTIONS"]["port"] == 465
    assert env.mailer_url("BULK_MAILER_URL") == {"BACKEND": EMAIL_SCHEMES["memorymail"]}


@requires_django_61
@pytest.mark.parametrize(
    "url",
    [
        "smtps://user:pass@mail.example.com/?timeout=5",
        "filemail:///tmp/app-messages",
        "consolemail://",
        "memorymail://",
        "dummymail://",
    ],
)
def test_mailer_config_is_accepted_by_django(url):
    from django.conf import settings
    from django.core.mail import mailers
    from django.test import override_settings

    if not settings.configured:
        settings.configure()

    with override_settings(MAILERS={"default": MailerPlugin().get_backend(url)}):
        assert mailers["default"] is not None
