from django.urls import path

from notes import items


urlpatterns = [
    path("items/", items.Items.as_view()),
    path("child-items/", items.ChildItems.as_view()),
    path("mixed-items/", items.MixedItems.as_view()),
    path("read-items/", items.ReadOnlyItems.as_view()),
    path("dynamic-items/", items.DynamicItems.as_view()),
    path("pages/", items.PageListView.as_view()),
    path("pages/new/", items.PageCreateView.as_view()),
    path("other-page/", items.OtherPageView.as_view()),
    path("form/", items.PageFormView.as_view()),
]
