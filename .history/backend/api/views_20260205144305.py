from rest_framework import viewsets
from .models import MissingPerson
from .serializers import MissingPersonSerializer


class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer
