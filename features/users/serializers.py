from rest_framework import serializers
from .models import User, UserConsent

# ------------------- User Create Serializer -------------------
class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    otp_code = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "name",
            "role",
            "password",
            "otp_code",
        ]
        read_only_fields = ["id"]

    def validate_role(self, value):
        if value == User.Role.ADMIN:
            raise serializers.ValidationError("Cannot register with admin role.")
        if value not in [User.Role.CLIENT, User.Role.THERAPIST]:
            raise serializers.ValidationError("Invalid role.")
        return value

    def create(self, validated_data):
        validated_data.pop("otp_code", None)
        return User.objects.create_user(**validated_data)

# ------------------- Login Serializer -------------------

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class SendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp_code = serializers.CharField(write_only=True)


class UserConsentSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserConsent
        fields = [
            "terms_accepted",
            "privacy_accepted",
            "health_disclaimer_accepted",
            "accepted_at",
        ]
        read_only_fields = ["accepted_at"]


# ------------------- Refresh Serializer -------------------

class RefreshSerializer(serializers.Serializer):
    refresh = serializers.CharField()

# ------------------- User Read Serializer -------------------
class UserReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "name",
            "role",
            "created_at",
            "updated_at",
        ]

# ------------------- User Update Serializer -------------------
class UserUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "name",
            "password",
        ]

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        instance.save()
        return instance