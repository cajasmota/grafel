from mixins import ListMixin

class UserViewSet(ListMixin):
    def extra(self):
        return self.list()

def go():
    v = UserViewSet()
    v.list()
