from functools import wraps

from fastapi.responses import JSONResponse


class NotFound(LookupError):
    pass


def swallow(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (ValueError, OverflowError) as exc:
            return JSONResponse(status_code=400, content={"detail": f"invalid {exc}"})
        except NotFound:
            return JSONResponse(status_code=404, content={"detail": "not found"})
        except Exception:
            return JSONResponse(status_code=500, content={"detail": "something broke"})

    return inner
