# from rest_framework.exceptions import ValidationError
# from rest_framework import serializers
# from .models import StringAnalysis

# class StringInputSerializer(serializers.Serializer):
#     # validates the input for the POST /strings endpoint.
#     value = serializers.CharField(
#         required=True,
#         allow_blank=False,
#         error_messages={
#             'required': 'Invalid request body or missing "value" field',
#             'blank': '"value" field cannot be empty'
#         }
#     )

#     def validate_value(self, data):
#         # check that 'value' is actually a string, Handles the 422 Unprocessable Entity requirement,
#         original_value = self.initial_data.get('value')
#         if not isinstance(original_value, str):
#             raise ValidationError(
#                 "Invalid data type for \"value\" (must be string)", 
#                 code='invalid_type'
#             )
#         return data


# class StringAnalysisSerializer(serializers.ModelSerializer):
#     # convert the StringAnalysis model object into the required JSON response.
    
#     properties = serializers.SerializerMethodField()

#     class Meta:
#         model = StringAnalysis
#         fields = ['id', 'value', 'properties', 'created_at']
#                 read_only_fields = ['id', 'value', 'properties', 'created_at']

#     def get_properties(self, obj: StringAnalysis) -> dict:
#         return {
#             "length": obj.length,
#             "is_palindrome": obj.is_palindrome,
#             "unique_characters": obj.unique_characters,
#             "word_count": obj.word_count,
#             "sha256_hash": obj.id,  # the hash is the model's ID
#             "character_frequency_map": obj.character_frequency_map
#         }


# the below code is for in-memory db 
# api/serializers.py

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

class StringInputSerializer(serializers.Serializer):
    """
    Validates the input for the POST /strings endpoint.
    """
    value = serializers.CharField(
        required=True,
        allow_blank=False,
        error_messages={
            'required': 'Invalid request body or missing "value" field',
            'blank': '"value" field cannot be empty'
        }
    )

    def validate_value(self, data):
        """
        Check that 'value' is *originally* a string.
        (Handles the 422 Unprocessable Entity requirement).
        """
        original_value = self.initial_data.get('value')
        
        if not isinstance(original_value, str):
            raise ValidationError(
                "Invalid data type for \"value\" (must be string)", 
                code='invalid_type'
            )
        return data
