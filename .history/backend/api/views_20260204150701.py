from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from .models import User, MissingPerson
from .serializers import UserSerializer, MissingPersonSerializer
from .ai.video_to_frames import extract_frames
from .ai.detect import detect_faces
from .ai.recognize import recognize_face
from django.conf import settings
import os

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all()
    serializer_class = MissingPersonSerializer
    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = serializer.save()
        return Response(
            {
                "reference_id": str(obj.reference_id),
                "message": "Submitted successfully",
            },
            status=status.HTTP_201_CREATED,
        )


