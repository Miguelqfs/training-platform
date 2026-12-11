from dataclasses import dataclass
from typing import TYPE_CHECKING

from app.reports.service import AccessReportService
from app.users.service import UserService
from app.workouts.service import WorkoutService

if TYPE_CHECKING:
    from app.accesses.publisher import AccessEventPublisher
    from app.repositories import Repositories


@dataclass(frozen=True)
class ApplicationContext:
    users: UserService
    workouts: WorkoutService
    reports: AccessReportService
    repositories: "Repositories | None" = None
    access_events: "AccessEventPublisher | None" = None
