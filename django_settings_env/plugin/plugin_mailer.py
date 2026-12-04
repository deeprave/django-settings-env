from django import VERSION as DJANGO_VERSION

from . import EnvPlugin, ConfigDict, register_plugin, convert_values, is_true
from .plugin_email import EMAIL_SCHEMES
from ..parser import ParsedUrl

SMTP_SCHEMES = {"smtp", "smtps", "smtp+tls", "smtp+ssl"}
BOOLEAN_OPTIONS = {"use_tls", "use_ssl", "fail_silently"}


@register_plugin("mailer_url")
class MailerPlugin(EnvPlugin):
    """
    Plugin for handling a single Django 6.1+ MAILERS alias configuration
    """

    VAR = "MAILER_URL"
    CONTEXTS = ["email"]

    @staticmethod
    def scheme_options(scheme: str, parsed: ParsedUrl) -> dict:
        """Options derived from the URL, limited to those the backend accepts."""
        if scheme == "filemail":
            return {"file_path": parsed.path[1:] if parsed.path else None}
        if scheme not in SMTP_SCHEMES:
            return {}
        options = {}
        default_port = 25
        if scheme in {"smtps", "smtp+tls"}:
            options["use_tls"] = True
            default_port = 587
        elif scheme == "smtp+ssl":
            options["use_ssl"] = True
            default_port = 465
        return options | {
            "host": parsed.hostname or "localhost",
            "port": int(parsed.port) if parsed.port else default_port,
            "username": parsed.username,
            "password": parsed.password,
        }

    def get_backend(self, url: str, **kwargs) -> object:
        if DJANGO_VERSION < (6, 1):
            raise ValueError("mailer_url requires Django 6.1 or later")

        parsed = self.parse_url(url, context=self.CONTEXTS)
        backend = kwargs.get("backend", None)
        options = ConfigDict(kwargs.get("options", {}))
        config = ConfigDict()

        if not parsed.scheme:
            raise ValueError("Missing mailer scheme or url parse error")
        try:
            scheme = self.resolve_scheme(parsed, EMAIL_SCHEMES)
            config["BACKEND"] = backend or EMAIL_SCHEMES[scheme]
        except KeyError as e:
            raise ValueError(f"Unknown mailer scheme: {parsed.scheme}") from e

        options.update(self.scheme_options(scheme, parsed))
        if parsed.qs:
            options.update(parsed.qs)
        convert_values(options)
        for key in BOOLEAN_OPTIONS & options.keys():
            options[key] = is_true(options[key])
        if options:
            config["OPTIONS"] = dict(options)
        return config
