from tasks import refresh_building

class View:
    def update(self):
        refresh_building.delay(1)

    def later(self):
        refresh_building.apply_async(args=[1])
