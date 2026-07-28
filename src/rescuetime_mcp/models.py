"""Pydantic models for RescueTime API responses."""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class DailySummary(BaseModel):
    """Daily summary from the Daily Summary Feed API."""

    date: str
    productivity_pulse: float
    very_productive_percentage: float
    productive_percentage: float
    neutral_percentage: float
    distracting_percentage: float
    very_distracting_percentage: float
    all_productive_percentage: float
    all_distracting_percentage: float
    total_hours: float
    very_productive_hours: float
    productive_hours: float
    neutral_hours: float
    distracting_hours: float
    very_distracting_hours: float
    all_productive_hours: float
    all_distracting_hours: float
    total_duration_formatted: str
    very_productive_duration_formatted: str
    productive_duration_formatted: str
    neutral_duration_formatted: str
    distracting_duration_formatted: str
    very_distracting_duration_formatted: str
    all_productive_duration_formatted: str
    all_distracting_duration_formatted: str


class ProductivitySummary(BaseModel):
    """Time by productivity level, aggregated over a date range.

    Built from the Analytic Data API with restrict_kind='productivity', which
    sums raw seconds server-side. Unlike adding up per-activity rows, nothing is
    lost to per-activity rounding, so these totals match RescueTime's own reports.
    """

    start_date: str
    end_date: str
    very_productive_seconds: int = 0
    productive_seconds: int = 0
    neutral_seconds: int = 0
    distracting_seconds: int = 0
    very_distracting_seconds: int = 0

    @property
    def total_seconds(self) -> int:
        """All logged time in the range."""
        return (
            self.very_productive_seconds
            + self.productive_seconds
            + self.neutral_seconds
            + self.distracting_seconds
            + self.very_distracting_seconds
        )

    @property
    def all_productive_seconds(self) -> int:
        """Very productive + productive."""
        return self.very_productive_seconds + self.productive_seconds

    @property
    def all_distracting_seconds(self) -> int:
        """Distracting + very distracting."""
        return self.distracting_seconds + self.very_distracting_seconds


class AnalyticDataRow(BaseModel):
    """A single row from the Analytic Data API.

    The API returns arrays where:
    - Row 0: Rank (for ranked perspective)
    - Row 1: Time spent (seconds)
    - Row 2: Number of people (always 1 for personal)
    - Row 3: Activity/Category name
    - Row 4: Category (for activities) or blank
    - Row 5: Productivity score (-2 to 2)
    """

    rank: int
    time_seconds: int
    name: str
    category: Optional[str] = None
    productivity: int  # -2=very distracting, -1=distracting, 0=neutral, 1=productive, 2=very productive

    @property
    def time_hours(self) -> float:
        """Time in hours."""
        return self.time_seconds / 3600

    @property
    def time_minutes(self) -> float:
        """Time in minutes."""
        return self.time_seconds / 60

    @property
    def productivity_label(self) -> str:
        """Human-readable productivity label."""
        labels = {
            2: "Very Productive",
            1: "Productive",
            0: "Neutral",
            -1: "Distracting",
            -2: "Very Distracting",
        }
        return labels.get(self.productivity, "Unknown")


class HourlyData(BaseModel):
    """Hourly productivity data from interval perspective."""

    hour: int  # 0-23
    date: str
    time_seconds: int
    productivity: int

    @property
    def time_minutes(self) -> float:
        """Time in minutes."""
        return self.time_seconds / 60
