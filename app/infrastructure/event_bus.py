"""Hodisalar shinasining jarayon ichidagi (in-process) amalga oshirilishi."""
import logging
from collections import defaultdict
from collections.abc import Callable

from app.domain.events import Hodisa
from app.domain.ports import HodisaShinasi

log = logging.getLogger("dokon.shina")


class InProcessHodisaShinasi(HodisaShinasi):
    def __init__(self) -> None:
        self._obunachilar: dict[type[Hodisa], list[Callable[[Hodisa], None]]] = defaultdict(list)

    def obuna(self, hodisa_turi: type[Hodisa], ishlovchi: Callable[[Hodisa], None]) -> None:
        self._obunachilar[hodisa_turi].append(ishlovchi)

    def chiqarish(self, hodisa: Hodisa) -> None:
        for ishlovchi in self._obunachilar.get(type(hodisa), []):
            try:
                ishlovchi(hodisa)
            except Exception:  # bitta ishlovchi xatosi boshqalarni to'xtatmasligi kerak
                log.exception("Hodisa ishlovchisida xato", extra={"hodisa": type(hodisa).__name__})
