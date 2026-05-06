from rest_framework import serializers
from django.db import transaction
from .models import Product, Order, OrderItem

from django.contrib.auth.models import User
from rest_framework import serializers

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomLoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        data['username'] = self.user.username
        data['user_id'] = self.user.id

        return data
    
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password']
        )
        return user
    
class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock cannot be negative")
        return value

class ProductListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'
    
class OrderItemInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField()

# class OrderItemSerializer(serializers.ModelSerializer):
#     product_name = serializers.CharField(source='product.name')
#     product_price = serializers.DecimalField(
#         source='product.price',
#         max_digits=10,
#         decimal_places=2
#     )

#     class Meta:
#         model = OrderItem
#         fields = ['order', 'product_name', 'product_price', 'quantity']

class OrderSerializer(serializers.ModelSerializer):
    # items = OrderItemSerializer(many=True)
    order_items = OrderItemInputSerializer(many=True, write_only=True)  # for POST

    class Meta:
        model = Order
        fields = ['id', 'order_items', 'total_price', 'created_at']
        read_only_fields = ['total_price', 'created_at']

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Order must have at least one item")

        for item in items:
            if item['quantity'] <= 0:
                raise serializers.ValidationError("Quantity must be > 0")
        return items

    @transaction.atomic
    def create(self, validated_data):
        # user = self.context['request'].user
        items_data = validated_data.pop('order_items')

        order = Order.objects.create( total_price=0)
        total_price = 0

        for item in items_data:
            try:
                product = Product.objects.get(id=item['product_id'])
            except Product.DoesNotExist:
                raise serializers.ValidationError("Product not found")

            if product.stock < item['quantity']:
                raise serializers.ValidationError(f"Insufficient stock for {product.name}")

            # reduce stock
            product.stock -= item['quantity']
            product.save()

            # create order item
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item['quantity']
            )

            total_price += product.price * item['quantity']

        order.total_price = total_price
        order.save()

        return order