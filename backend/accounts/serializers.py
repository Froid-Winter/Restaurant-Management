from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email
        try:
            employee = user.employee
            token['employee'] = {
                'id': employee.id,
                'role': employee.role,
                'branch': employee.branch.id,
                'branch_name': employee.branch.name,
            }
        except Exception:
            token['employee'] = None
        return token
