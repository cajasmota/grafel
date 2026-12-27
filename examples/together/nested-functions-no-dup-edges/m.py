def p():
    pass

def q():
    pass

def outer_a():
    def run():
        p()
    run()

def outer_b():
    def run():
        q()
    run()
