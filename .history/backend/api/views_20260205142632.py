from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import MissingPerson
from .serializers import MissingPersonSerializer


class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all()
    serializer_class = MissingPersonSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save()

        return Response({
            "reference_id": obj.reference_id,
            "message": "Missing person submitted successfully"
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def status(self, request):
        email = request.query_params.get("email")
        if not email:
            return Response({"error": "Email required"}, status=400)

        records = MissingPerson.objects.filter(email=email)
        data = [
            {
                "reference_id": r.reference_id,
                "status": r.status
            } for r in records
        ]
        return Response(data)
