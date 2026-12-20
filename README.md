# env-config-guard
Typed environment variable loader with schema validation and secret redaction.

## Quick start

Use Python 3.8+ with the standard library. Save `env_config_guard.py` alongside
your application. Pass a mapping for tests or omit it to read `os.environ`.

```python
from env_config_guard import Field, load_config, redact

schema = {
    "HOST": Field(),
    "PORT": Field(int, required=False, default="8080"),
    "DEBUG": Field(bool, required=False),
    "PIN": Field(secret=True),
}
config = load_config(schema, {"HOST": "localhost", "PIN": "example"})
print(redact(config, schema))
# {'HOST': 'localhost', 'PORT': 8080, 'PIN': '***'}
```

Only declared keys are loaded. Missing required keys and conversion failures
raise one `ValueError` listing the affected names without their values.
Optional fields without defaults are omitted when absent. Defaults are strings
parsed like environment values. An empty string counts as present.

- `str` preserves whitespace. `int` and `float` use Python's conversions.
- `bool` accepts yes/no, true/false, on/off and 1/0, ignoring case and outer spaces.
- `list` splits on commas, trims items and drops empty entries.

Log the result of `redact(config, schema)` only. It returns a shallow copy,
masking undeclared keys, explicit secrets and names containing token, secret,
password, passwd, API key or private key (case insensitive, optional underscore
between words). Mark other sensitive fields explicitly. Values are not inspected.

Run `python3 -m unittest -v` from the repository root.
