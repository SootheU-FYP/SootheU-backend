from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .serializers import CopingMechanismSerializer
from .services import CopingMechanismService


class CopingListCreateView(APIView):

    permission_classes = [IsAuthenticatedOrReadOnly]

    ''' GET /copings/?category=anxiety  -> list (filtered by category if provided) '''
    def get(self, request):
        category = request.query_params.get("category")
        query_set = CopingMechanismService.list_by_category(category)
        serializer = CopingMechanismSerializer(query_set, many=True)
        return Response(serializer.data)
    
    ''' POST /copings/ -> create '''
    def post(self, request):
        serializer = CopingMechanismSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        model_data = serializer.validated_data
        coping_mechanism_instance = CopingMechanismService.create(model_data)
        response = CopingMechanismSerializer(coping_mechanism_instance)
        return Response(response.data, status=status.HTTP_201_CREATED)


class CopingDetailView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    ''' PUT /copings/{id}/ '''
    def patch(self, request, id: int):
        serializer = CopingMechanismSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        coping_mechanism_instance = CopingMechanismService.update(id, serializer.validated_data)
        response = CopingMechanismSerializer(coping_mechanism_instance)
        return Response(response.data, status=status.HTTP_200_OK)
    
    ''' DELETE /copings/{id}/ '''
    def delete(self, request, id: int):
        CopingMechanismService.delete(id)
        return Response(status=status.HTTP_204_NO_CONTENT)