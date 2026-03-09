from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import MissingPerson
from .serializers import MissingPersonSerializer


@api_view(["GET"])
def get_report_details(request, reference_id):
    try:
        report = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=404)

    serializer = MissingPersonSerializer(report)
    return Response(serializer.data)


@api_view(["GET"])
def check_status(request, reference_id):
    try:
        report = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=404)

    return Response({
        "status": report.status,
        "message": "Face detection and CCTV matching in progress"
    })
