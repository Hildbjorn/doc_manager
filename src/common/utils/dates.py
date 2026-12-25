"""
Утилиты для работы с датами и временем.
"""

from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class DateUtils:
    """Класс утилит для обработки дат."""

    YEARS: list[tuple[int, int]] = [
        (year, year) for year in range(
            datetime.now().year - 100,
            datetime.now().year + 101,
        )
    ]

    PERIOD: list[tuple[int, int]] = [(i, i) for i in range(1, 21)]

    @staticmethod
    def get_current_year() -> int:
        return datetime.now().year

    @staticmethod
    def get_current_month() -> int:
        return datetime.now().month

    @staticmethod
    def get_current_date() -> date:
        return datetime.now().date()

    @staticmethod
    def get_current_datetime(timezone: str | None = None) -> datetime:
        if timezone:
            try:
                return datetime.now(ZoneInfo(timezone))
            except ZoneInfoNotFoundError:
                print(f'Неизвестная таймзона: {timezone}')
        return datetime.now()

    @staticmethod
    def calculate_period(start_year: int, end_year: int | None = None) -> int:
        if end_year is None:
            end_year = DateUtils.get_current_year()
        if start_year > end_year:
            raise ValueError('Год начала не может быть больше года окончания.')
        return end_year - start_year
