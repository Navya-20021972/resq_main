from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import MissingPerson
from .serializers import MissingPersonSerializer


class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer

    # ✅ NEW API: fetch reference ID using email
    @action(detail=False, methods=["get"], url_path="by-email")
    def get_by_email(self, request):
        email = request.query_params.get("email")

        if not email:
            return Response(
                {"error": "Email is required"},
                status=400
            )

        reports = MissingPerson.objects.filter(email=email)

        if not reports.exists():
            return Response(
                {"message": "No reports found for this email"},
                status=404
            )

        reference_ids = [
            str(report.reference_id) for report in reports
        ]

        return Response({
            "reference_ids": reference_ids
        })
