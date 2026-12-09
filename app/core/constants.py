"""All statuses and roles are defined here and nowhere else."""


class Role:
    OWNER = "owner"          # clinic owner / manager
    MANAGER = "manager"      # branch manager
    RECEPTION = "reception"  # front desk
    OPERATOR = "operator"    # chat operator / support
ROLES = [Role.OWNER, Role.MANAGER, Role.RECEPTION, Role.OPERATOR]


class AppointmentStatus:
    TEMP = "temp"            # temporary booking (awaiting deposit)
    CONFIRMED = "confirmed"  # final confirmation
    CANCELLED = "cancelled"
    DONE = "done"
    NO_SHOW = "no_show"
STATUSES = [AppointmentStatus.TEMP, AppointmentStatus.CONFIRMED,
            AppointmentStatus.CANCELLED, AppointmentStatus.DONE,
            AppointmentStatus.NO_SHOW]


class PaymentStatus:
    PENDING = "pending"                    # recorded, awaiting verification
    GATEWAY_VERIFIED = "gateway_verified"  # verified by payment gateway
    MANUAL_VERIFIED = "manual_verified"    # verified by a human
    REJECTED = "rejected"


class PaymentMethod:
    GATEWAY = "gateway"
    RECEIPT_IMAGE = "receipt_image"
    IN_PERSON = "in_person"


class Channel:
    TELEGRAM = "telegram"
    WEB_WIDGET = "web_widget"
    SMS = "sms"
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    INSTAGRAM = "instagram"


class Intent:
    INFO = "info"            # general question
    BOOK = "book"
    CANCEL = "cancel"
    PAYMENT = "payment"
    COMPLAINT = "complaint"
    EMERGENCY = "emergency"  # urgent -> human handoff
    HANDOFF = "handoff"


class HandoffStatus:
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"


class ConversationStatus:
    ACTIVE = "active"
    CLOSED = "closed"


class EventType:  # for processed_events (idempotency)
    WEBHOOK = "webhook"
    SCHEDULER = "scheduler"
