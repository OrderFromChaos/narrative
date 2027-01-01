## Logging

Log a stable event name as the message, and put each value in `extra={...}`. Then a search for the
event name matches each record of the event. (Q08)

**Get each module's logger with `logging.getLogger(__name__)`.** In a package used as a library, add
`logging.NullHandler()` to the package logger once, in the package's top-level `__init__.py`.
When the package logger doesn't have a NullHandler, the last-resort handler prints the package's warnings to
stderr in a program that doesn't configure logging.
In a program, configure logging once, in `main()`, and don't add a NullHandler. (R10-nullhandler)

**Use JSONL output only for machine reading. For terminal output, don't use JSONL.** (R5-03,
R8-D23-resolved)

- **In a service, or any program whose logs are collected, log JSONL.** Always import JSONL logging
  from a shared module. Don't vendor JSONL logging.

- **In a single-file tool run by hand, use the short field formatter below.**

**Use a formatter that prints the fields of `extra`, such as `FieldFormatter`.** `logging.Formatter`
drops the fields of `extra`. When logging is set up with `basicConfig(format='%(levelname)s
%(message)s')`, `LOG.warning('merge.rejected', extra={'rejected': 4812, 'total': 10000})` prints
`WARNING merge.rejected`, and the printed line doesn't have the counts (R4-02). (R5-09)

```python
_STANDARD = frozenset(logging.LogRecord('', 0, '', 0, '', None, None).__dict__) | {'message', 'asctime'}
_LOCATION = ('module', 'lineno', 'funcName')


class FieldFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        extra = {k: v for k, v in record.__dict__.items() if k not in _STANDARD}
        located = {key: getattr(record, key) for key in _LOCATION}
        fields = ' '.join(f'{k}={v}' for k, v in sorted({**located, **extra}.items()))
        return f'{record.levelname} {record.getMessage()} {fields}'
```

When the handler has `FieldFormatter`, the `merge.rejected` call prints `WARNING merge.rejected
funcName=merge lineno=88 module=loader rejected=4812 total=10000`. The line has the counts
`rejected` and `total`, and the module, function, and line of the call.
