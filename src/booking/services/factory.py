from booking.adapters.in_memory_repository import InMemoryBookingRepository
from booking.adapters.logging_notifier import LoggingNotifier
from booking.adapters.system_clock import SystemClock, UuidIdGenerator
from booking.services.booking_service import BookingService
from booking.services.policies import policy_for

# Создаем единый репозиторий на все приложение.
# Иначе FastAPI будет создавать новый пустой репозиторий на каждый запрос.
_repository = InMemoryBookingRepository()


def get_booking_service() -> BookingService:
    """Собирает сервис для API. Пока использует InMemory-репозиторий."""
    return BookingService(
        repository=_repository,
        clock=SystemClock(),
        ids=UuidIdGenerator(),
        notifier=LoggingNotifier(),
        policy_for=policy_for,
    )
