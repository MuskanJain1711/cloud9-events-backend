from enum import Enum

class UserRole(str, Enum):
    CLIENT = "client"
    PLANNER = "planner"
    ADMIN = "admin"

class PlanningTier(str, Enum):
    PREMIUM_STANDARD = "PREMIUM_STANDARD"
    LUXURY_ELITE = "LUXURY_ELITE"

class DurationType(str, Enum):
    ONE_DAY = "1_DAY"
    TWO_DAYS = "2_DAYS"
    MULTI_DAY = "MULTI_DAY"

class SuggestionCategory(str, Enum):
    THEME_STAGING = "Theme & Staging"
    GASTRONOMY_FEAST = "Gastronomy & Feast"
    ENTERTAINMENT_FLOW = "Entertainment & Flow"
    LOGISTICS_RISK = "Logistics & Risk"
    TIMELINE_PACING = "Timeline & Pacing"
