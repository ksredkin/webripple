class WebRippleError(Exception):
    status_code: int = 500


class MonitorError(WebRippleError):
    status_code: int = 500


class MonitorNotFoundError(MonitorError):
    status_code = 404


class RuleNotFoundError(MonitorError):
    status_code: int = 404
