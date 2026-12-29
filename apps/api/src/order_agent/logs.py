"""How the logs look, and the one place that writes an error.

Each layer lets an error rise, or turns it into one of ours with `raise … from`. Whoever
answers the person, a route or a command, calls `log_error`, so it is written only once.
"""

import logging
import sys
from traceback import walk_tb
from typing import TextIO

import structlog
from structlog.stdlib import ProcessorFormatter
from structlog.typing import EventDict, Processor

from order_agent.domain.errors import DomainError, UnavailableError


def configure_logs(output: TextIO = sys.stderr) -> None:
    """Text for a person at a terminal, one JSON per line for everything else."""
    # Also for what uvicorn and the other libraries write.
    shared: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
    ]
    # Neither shows the value of the variables: there are tokens and emails in them.
    render: list[Processor] = (
        [
            structlog.dev.ConsoleRenderer(
                exception_formatter=structlog.dev.plain_traceback
            )
        ]
        if output.isatty()
        else [
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ]
    )
    structlog.configure(
        processors=[*shared, ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
    )
    handler = logging.StreamHandler(output)
    handler.setFormatter(
        ProcessorFormatter(
            foreign_pre_chain=shared,
            processors=[
                ProcessorFormatter.remove_processors_meta,
                _add_layer,
                *render,
            ],
        )
    )
    logging.getLogger().handlers = [handler]
    logging.getLogger("order_agent").setLevel(logging.INFO)
    # It brings its own format, and would write each line twice.
    for name in ("uvicorn", "uvicorn.access"):
        logger = logging.getLogger(name)
        if logger.handlers:  # Without them it was told not to write: `--no-access-log`.
            logger.handlers.clear()
            logger.propagate = True


def log_error(error: DomainError) -> None:
    log: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger("order_agent")
    if isinstance(error, UnavailableError):
        log.error(str(error), exc_info=error)
    else:  # A rule said no. Nothing is broken, so there is nothing to trace.
        log.info(str(error), error=type(error).__name__, layer=_layer(error))


def _add_layer(_: object, __: str, event: EventDict) -> EventDict:
    exc_info = event.get("exc_info")
    error = exc_info[1] if isinstance(exc_info, tuple) else exc_info
    if isinstance(error, BaseException):
        event["layer"] = _layer(error)
    return event


def _layer(error: BaseException) -> str | None:
    """Where in our code it started, like `domain` or `adapters.postgres`."""
    modules = [
        str(frame.f_globals.get("__name__")).split(".")
        for frame, _ in walk_tb(error.__traceback__)
    ]
    ours = [path[1:] for path in modules if path[0] == "order_agent"]
    return ".".join(ours[-1][:-1] or ours[-1]) if ours else None
