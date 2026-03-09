from rest_framework import viewsets
from .models import MissingPerson
from .serializers import MissingPersonSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import MissingPerson

from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(["GET"])
def get_reference_by_email(request, email):
    records = MissingPerson.objects.filter(email=email)

    if not records.exists():
        return Response({"references": []})

    reference_ids = [str(r.reference_id) for r in records]
    return Response({"references": reference_ids})

class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer
