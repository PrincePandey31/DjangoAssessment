from django.http import HttpResponse
from django.urls import path


def index(request):
    return HttpResponse("Run python manage.py test -v 2 to see the assessment results.")


urlpatterns = [path("", index)]
