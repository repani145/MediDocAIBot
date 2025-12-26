from django.urls import path
from .views import ChatHistoryView, HomeView, UploadView,ALLCollectionsView, QueryView

urlpatterns = [
    path('', HomeView.home, name='home'),
    path('upload/', UploadView.as_view(), name='upload'),
    path('collections/', ALLCollectionsView.as_view(), name='collections'),
    path('chat/', QueryView.as_view(), name='query'),
    path("chat/history/<str:collection_name>/", ChatHistoryView.as_view(), name="chat_history"),

]

