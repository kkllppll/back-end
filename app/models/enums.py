import enum



class InvitationStatus(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    declined = "declined"
    cancelled = "cancelled"

    
class CompanyRole(str, enum.Enum):
    member = "member"
    admin = "admin"

    
