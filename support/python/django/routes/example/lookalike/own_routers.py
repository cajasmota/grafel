class DefaultRouter:
    """No router of Django REST."""

    def register(self, prefix, view):
        self.urls = []
