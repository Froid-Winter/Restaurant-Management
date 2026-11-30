from datetime import timedelta

from rest_framework import serializers
from reservations.models import Customer, Reservation


class ReservationSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(write_only=True, required=False)
    phone = serializers.CharField(write_only=True, required=False)
    email = serializers.EmailField(write_only=True, required=False, allow_blank=True, default="")
    customer_full_name = serializers.CharField(source="customer.full_name", read_only=True)
    table_number = serializers.IntegerField(source="table.table_number", read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            "customer",
            "customer_name",
            "phone",
            "email",
            "customer_full_name",
            "table",
            "table_number",
            "reservation_time",
            "guests",
            "status",
            "created_at",
        ]
        extra_kwargs = {
            "customer": {"required": False},
        }

    def validate(self, data):
        if self.instance is None:
            has_customer_id = data.get("customer") is not None
            has_customer_details = bool(data.get("customer_name") and data.get("phone"))
            if not has_customer_id and not has_customer_details:
                raise serializers.ValidationError(
                    "Provide either 'customer' or both 'customer_name' and 'phone'."
                )

        table = data.get("table") or (self.instance.table if self.instance else None)
        reservation_time = data.get("reservation_time") or (
            self.instance.reservation_time if self.instance else None
        )
        guests = data.get("guests") if "guests" in data else (
            self.instance.guests if self.instance else None
        )

        if guests is not None and guests < 1:
            raise serializers.ValidationError({"guests": "Number of guests must be at least 1."})

        if table and guests is not None and guests > table.capacity:
            raise serializers.ValidationError(
                {"guests": f"Table {table.table_number} only seats {table.capacity} guests."}
            )

        if not table or not reservation_time:
            return data

        window_start = reservation_time - timedelta(hours=2)
        window_end = reservation_time + timedelta(hours=2)
        existing = Reservation.objects.filter(
            table=table,
            reservation_time__gt=window_start,
            reservation_time__lt=window_end,
            status__in=["reserved", "checked_in"],
        )

        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)

        if existing.exists():
            raise serializers.ValidationError(
                "Table is already reserved for this time."
            )

        return data

    def create(self, validated_data):
        customer_name = validated_data.pop("customer_name", None)
        phone = validated_data.pop("phone", None)
        email = validated_data.pop("email", "")

        if validated_data.get("customer") is None:
            customer, _ = Customer.objects.get_or_create(
                phone=phone,
                defaults={"full_name": customer_name, "email": email},
            )
            validated_data["customer"] = customer

        return super().create(validated_data)
