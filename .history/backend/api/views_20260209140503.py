from rest_framework import viewsets
from .models import MissingPerson
from .serializers import MissingPersonSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import MissingPerson
from .serializers import MissingPersonSerializer

@api_view(["GET"])
def get_report_status(request, reference_id):
    try:
        report = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=404)

    return Response({
        "status": report.status,
        "current_step": report.current_step,
        "last_updated": report.updated_at
    })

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
