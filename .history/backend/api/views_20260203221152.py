from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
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
            "reference_id": str(obj.reference_id),
            "message": "Submitted successfully"
        })

from rest_framework.decorators import api_view

@api_view(['GET'])
def get_status(request, reference_id):
    obj = MissingPerson.objects.get(reference_id=reference_id)
    return Response({
        "name": obj.name,
        "status": obj.status,
        "last_seen_location": obj.last_seen_location
    })
