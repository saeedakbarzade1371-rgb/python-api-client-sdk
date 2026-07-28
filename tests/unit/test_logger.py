import logging

from api_client.logger import configure_default_logging, get_logger


def test_get_logger_default():
    logger = get_logger()
    assert logger.name == "api_client"


def test_get_logger_child():
    logger = get_logger("http.request")
    assert logger.name == "api_client.http.request"


def test_configure_default_logging_plain():
    root = logging.getLogger("api_client")
    # پاک‌سازی handlers قبلی
    root.handlers.clear()
    configure_default_logging(level="DEBUG", structured=False)
    # باید یک StreamHandler وجود داشته باشد
    # (ما stream را set نکردیم، فقط بررسی کنیم handler اضافه شده)    assert len(root.handlers) == 1
    assert isinstance(root.handlers[0], logging.StreamHandler)
    assert root.level == logging.DEBUG


def test_configure_default_logging_structured():
    root = logging.getLogger("api_client")
    root.handlers.clear()
    configure_default_logging(level="WARNING", structured=True)
    assert root.level == logging.WARNING
    assert len(root.handlers) == 1
    # فرمatter باید _StructuredFormatter باشد
    from api_client.logger import _StructuredFormatter

    assert isinstance(root.handlers[0].formatter, _StructuredFormatter)


def test_configure_removes_old_handlers():
    root = logging.getLogger("api_client")
    root.handlers.clear()
    # اضافه کردن یک handler دستی
    h1 = logging.StreamHandler()
    root.addHandler(h1)
    configure_default_logging(level="INFO", structured=False)
    # باید فقط یک handler (جدید) باقی بماند
    assert len(root.handlers) == 1
