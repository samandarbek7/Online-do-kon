"""Jurnal yuritish (logging) sozlamasi: JSON yoki oddiy matn ko'rinishida."""
import json
import logging
from contextvars import ContextVar
from datetime import datetime, timezone

# Har bir so'rovga berilgan noyob identifikator (log yozuvlarini bir-biriga bog'lash uchun)
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

_STANDART_MAYDONLAR = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        yozuv = {
            "vaqt": datetime.fromtimestamp(record.created, timezone.utc).isoformat(timespec="milliseconds"),
            "daraja": record.levelname,
            "logger": record.name,
            "xabar": record.getMessage(),
            "request_id": request_id_var.get(),
        }
        for kalit, qiymat in record.__dict__.items():
            if kalit not in _STANDART_MAYDONLAR:
                yozuv[kalit] = qiymat
        if record.exc_info:
            yozuv["xato"] = self.formatException(record.exc_info)
        return json.dumps(yozuv, ensure_ascii=False, default=str)


class MatnFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        asos = (
            f"{self.formatTime(record, '%H:%M:%S')} {record.levelname:<7} "
            f"[{request_id_var.get()}] {record.name}: {record.getMessage()}"
        )
        qoshimcha = {k: v for k, v in record.__dict__.items() if k not in _STANDART_MAYDONLAR}
        if qoshimcha:
            asos += f" {qoshimcha}"
        if record.exc_info:
            asos += "\n" + self.formatException(record.exc_info)
        return asos


def setup_logging(daraja: str = "INFO", format_turi: str = "json") -> None:
    ishlovchi = logging.StreamHandler()
    ishlovchi.setFormatter(JsonFormatter() if format_turi == "json" else MatnFormatter())
    ildiz = logging.getLogger()
    ildiz.handlers.clear()
    ildiz.addHandler(ishlovchi)
    ildiz.setLevel(daraja.upper())
    logging.getLogger("uvicorn.access").disabled = True  # so'rovlarni o'zimiz yozamiz
