from recycle.models import Category, Product
from rest_framework import serializers
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.routers import DefaultRouter


class CatsSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='cat_name')

    class Meta:
        model = Category
        fields = ['id', 'title']


class CatsViewSet(ReadOnlyModelViewSet):
    queryset = Category.objects.all().order_by('id')
    serializer_class = CatsSerializer
    pagination_class = None


class ProductSerializer(serializers.ModelSerializer):
    group_id = serializers.IntegerField(source='category_id')
    title = serializers.CharField(source='product_name')
    price = serializers.CharField(source='product_price')
    unit = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['group_id', 'title', 'price', 'unit']

    def get_unit(self, obj):
        if obj.color == 'Штук':
            return 'шт'
        return 'кг'


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.all().order_by('id')
    serializer_class = ProductSerializer
    pagination_class = None

    def get_queryset(self):
        qs = super().get_queryset()
        group_id = self.request.query_params.get('group_id')
        if group_id:
            qs = qs.filter(category_id=group_id)
        return qs


router = DefaultRouter()
router.register('category', CatsViewSet, basename='category')
router.register('products', ProductViewSet, basename='products')
