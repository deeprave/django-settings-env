# ChangeLog

### Release 6.2.0

- New `env.mailer_url()` handler (default variable `MAILER_URL`) returning a single
  Django 6.1+ `MAILERS` alias configuration (`BACKEND` plus lowercase `OPTIONS`).
  It accepts the same schemes as `email_url`, which is unchanged. Django 5.2 and 6.0
  remain supported; calling `mailer_url` on them raises `ValueError`.

### Release 6.1.0

- Flags in `DATABASE_URL` query strings are now correctly promoted onto the database alias.

### Release 6.0.0

- ⚠️  BREAKING CHANGE. Simplified environment-variable lookup by requiring `prefix=`
  to be set only when constructing `Env`. Method-level `prefix=` arguments are no longer
  supported.
- Plain variable names take precedence over their prefixed equivalents; for
  example, `DATABASE_URL` is used before `DJANGO_DATABASE_URL`.
- Prefix handling now uses Envex's `_lookup_candidates()` hook, providing one
  extension point for alternate variable-name strategies.
- Removed the recursive lookup workaround from `get()` and related helpers;
  Envex 5.1.0+ now performs the shared lookup consistently.
- Fixed deferred setting resolution and rendering, including interpolation,
  typed values, falsy defaults, and independent settings instances.
- Fixed task URLs using Unix sockets so their generated configuration retains
  the socket URL.
- URL handlers now match supported qualified schemes exactly, then fall back to
  their base scheme while preserving unrecognised qualifiers in generated URLs.
- New secrets_manager param can be passed from an existing Env to avoid
  unnecessary vault connection and auth handling (new Envex feature).

### Release 5.6.0

- Introduces a new QueuePlugin for handling queue configuration via queue URLs.
  These are parsed similarly to the cache URLs, but return a "URL" not a "LOCATION"

### Release 5.5.0

- Add overrides for is_set, is_true, is_all_set, is_any_set to respect
  the configured prefix.

### Release 5.4.2

 - Added support for redis+socket urls

### Release 5.4.0

 - Maintenance release (envex 4.2+ for nested and bar environment variable support)
 - Updated dependencies

### Release 5.3.5

- Use yarl for more robust url handling
- Update dependencies

### Release 5.3.3

- Workaround bug in publishing using the default setuptools and just use flit.

### Release 5.3.4

- Fixed a bug where the parsed port was missing in the database config

### Release 5.3.3

- Workaround bug in publishing using the default setuptools and just use flit.

### Release 5.3.0

- Unified all url parsing functions into a single module and return a ParsedUrl instead of a dictionary
- Use a standard ParsedUrl -> config conversion (instead of transform) for all plugins
- Refactored urls modules to use a plugin style architecture
  - Plugins define their own default environment variable "DATABASE_URL", "CACHE_URL", etc.
  - Plugins can override url parsing functions, if required
  - Plugins define the name of the function on the DjangoEnv object for url parsing in context
- A future version will provide a way to discover plugins in the current virtualenv, allowing for third-party plugins to be used

### Release 5.1.0

- Added "locmem" as an alias for "localmemcache" backend.
- Update dependencies
- Combined dev and test poetry groups and adjusted workflows
- Fixed a bug where repr() of a DeferredSettings instance would return a non-string (None) value

### Release 5.0.0

- Large refactoring of the codebase to improve performance and maintainability
- Removed support for queue configuration via single URL.
  The queue types that were previously supported no longer exist, and the configuration of queues varies too widely to easily support as a single url.
- refactored individual url parsers to use a common pattern with
  hooks for handling the various types of urls in separate modules, loaded only when a url of that type is used.
- Django < 4.0 is no longer supported (specifically for redis cache)
- Add support for the newer elasticsearch_dsl (or elasticsearch+dsl) search backend
- Enhanced documentation.

### Release 4.7.1

- Add support for Env(timeout) parameter (vault connection timeout)

### Release 4.7.0

- Use django core redis cache if using django >= 4.0

### Release 4.6.1

- upgrade envex to 2.2.0 for improved Vault support

### Release 4.6

- upgraded envex to 2.1.0, inherited hashicorp vault support
- cleaned up env() call behavior
- increase test coverage on core functinality
- add build & publish github action

### Release 4.5.0

- documentation cleanup
- code quality improvements

### Release 4.3.0

- fixed an issue evaluating DeferredSettings instance where __getattr__ would get skipped
- deferred values are now cached
