STATE = {"count": 0}


def greet(name):
    return f"hello {name}"


def bump():
    STATE["count"] += 1
    return STATE["count"]


def return_none():
    return None


def fail():
    raise ValueError("petta fixture failure")
