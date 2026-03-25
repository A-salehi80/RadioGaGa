from domain.exceptions.domain_exceptions import DomainException
from domain.exceptions.application_exceptions import ApplicationException


class InvalidFieldError(DomainException):
    def __int__(self, reason, field):
        super().__init__(f"{reason},{field}")


class InvalidMimeTypeException(ApplicationException):
    pass


class TrackNotFoundException(ApplicationException):
    pass


class TrackNotVotableException(ApplicationException):
    pass
class UploadLimitExceededException(ApplicationException):
    pass
