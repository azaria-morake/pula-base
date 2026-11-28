from enum import Enum


class UserRole(str, Enum):
    LEARNER = "LEARNER"
    FACILITATOR = "FACILITATOR"
    ADMIN = "ADMIN"


class CourseTier(str, Enum):
    FREEMIUM = "FREEMIUM"
    BASIC = "BASIC"
    PREMIUM = "PREMIUM"


class EnrolmentStatus(str, Enum):
    IN_PROGRESS = "IN_PROGRESS"
    PENDING_REVIEW = "PENDING_REVIEW"
    VERIFIED = "VERIFIED"


class SubmissionStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    VERIFIED = "VERIFIED"
    RESUBMIT_REQUESTED = "RESUBMIT_REQUESTED"


class IncubationStatus(str, Enum):
    ELIGIBLE_WAITLIST = "ELIGIBLE_WAITLIST"
    STALL_ASSIGNED = "STALL_ASSIGNED"
    ACTIVE_VENDOR = "ACTIVE_VENDOR"

