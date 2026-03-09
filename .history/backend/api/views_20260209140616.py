from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import MissingPerson
from .serializers import MissingPersonSerializer


class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer


@api_view(["GET"])
def get_report_by_reference(request, reference_id):
    try:
        report = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=404)

    serializer = MissingPersonSerializer(report)
    return Response(serializer.data)


@api_view(["GET"])
def get_report_status(request, reference_id):
    try:
        report = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=404)

    return Response({
        "status": report.status,
        "current_step": report.current_step,
        "updated_at": report.updated_at
    })
