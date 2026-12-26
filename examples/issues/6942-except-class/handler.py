import errs

def handle():
    try:
        work()
    except errs.NotFound:
        pass

def work():
    pass
