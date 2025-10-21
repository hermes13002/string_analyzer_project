# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from django.shortcuts import get_object_or_404

# from .models import StringAnalysis
# from .serializers import StringInputSerializer, StringAnalysisSerializer
# from .analyzer import analyze_string
# from .nlp_parser import parse_natural_language_query, ParseError, ConflictError

# class StringListCreateView(APIView):
#     """
#     POST /strings - create and analyze a new string
#     GET /strings - list all strings with optional filtering
#     """

#     def post(self, request):
#         """Creates and analyzes a new string"""
#         # validate incoming data
#         input_serializer = StringInputSerializer(data=request.data)
#         if not input_serializer.is_valid():
#             # figure out if it's a 422 or 400 error
#             errors = dict(input_serializer.errors)
#             value_errors = errors.get('value', [])
#             if any(getattr(e, 'code', None) == 'invalid_type' for e in value_errors):
#                 return Response(errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
#             return Response(errors, status=status.HTTP_400_BAD_REQUEST)

#         # extract the string value
#         validated = getattr(input_serializer, 'validated_data', None)
#         if not isinstance(validated, dict) or 'value' not in validated:
#             return Response({"error": "Invalid input: 'value' is required"}, status=status.HTTP_400_BAD_REQUEST)
#         value = validated['value']

#         # check if we already have this string
#         if StringAnalysis.objects.filter(value=value).exists():
#             return Response({"error": "String already exists in the system"}, status=status.HTTP_409_CONFLICT)

#         # analyze the string
#         properties = analyze_string(value)

#         # save to database (using hash as id)
#         try:
#             analysis_obj = StringAnalysis.objects.create(
#                 id=properties['sha256_hash'],
#                 value=value,
#                 length=properties['length'],
#                 is_palindrome=properties['is_palindrome'],
#                 unique_characters=properties['unique_characters'],
#                 word_count=properties['word_count'],
#                 character_frequency_map=properties['character_frequency_map']
#             )
#         except Exception as e:
#             return Response({"error": f"Failed to save data: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#         # return the created object
#         output_serializer = StringAnalysisSerializer(analysis_obj)
#         return Response(output_serializer.data, status=status.HTTP_201_CREATED)

#     def get(self, request):
#         """Get list of strings with optional filtering"""
#         queryset = StringAnalysis.objects.all()
#         filters_applied = {}

#         try:
#             # filter by palindrome status
#             is_palindrome_param = request.query_params.get('is_palindrome', None)
#             if is_palindrome_param is not None:
#                 if is_palindrome_param.lower() == 'true':
#                     queryset = queryset.filter(is_palindrome=True)
#                     filters_applied['is_palindrome'] = True
#                 elif is_palindrome_param.lower() == 'false':
#                     queryset = queryset.filter(is_palindrome=False)
#                     filters_applied['is_palindrome'] = False
#                 else:
#                     raise ValueError("Invalid value for 'is_palindrome'. Must be 'true' or 'false'.")

#             # filter by minimum length
#             min_length_param = request.query_params.get('min_length', None)
#             if min_length_param is not None:
#                 min_length = int(min_length_param)
#                 queryset = queryset.filter(length__gte=min_length)
#                 filters_applied['min_length'] = min_length

#             # filter by maximum length
#             max_length_param = request.query_params.get('max_length', None)
#             if max_length_param is not None:
#                 max_length = int(max_length_param)
#                 queryset = queryset.filter(length__lte=max_length)
#                 filters_applied['max_length'] = max_length

#             # filter by exact word count
#             word_count_param = request.query_params.get('word_count', None)
#             if word_count_param is not None:
#                 word_count = int(word_count_param)
#                 queryset = queryset.filter(word_count=word_count)
#                 filters_applied['word_count'] = word_count

#             # filter by character presence (case-sensitive)
#             contains_char_param = request.query_params.get('contains_character', None)
#             if contains_char_param is not None:
#                 if not isinstance(contains_char_param, str) or len(contains_char_param) == 0:
#                     raise ValueError("'contains_character' must be a non-empty string.")
                
#                 queryset = queryset.filter(value__contains=contains_char_param)
#                 filters_applied['contains_character'] = contains_char_param

#         except (ValueError, TypeError) as e:
#             return Response({"error": f"Invalid query parameter: {e}"}, status=status.HTTP_400_BAD_REQUEST)

#         # serialize and return results
#         serializer = StringAnalysisSerializer(queryset, many=True)
#         response_data = {
#             "data": serializer.data,
#             "count": queryset.count(),
#             "filters_applied": filters_applied
#         }
        
#         return Response(response_data, status=status.HTTP_200_OK)

# class StringDetailView(APIView):
#     """GET and DELETE operations for a specific string"""
    
#     def get_object_by_value(self, string_value):
#         """Helper to find string by value"""
#         return get_object_or_404(StringAnalysis, value=string_value)

#     def get(self, request, string_value):
#         """Retrieve a specific string's analysis"""
#         try:
#             analysis_obj = self.get_object_by_value(string_value)
#         except:
#             return Response({"error": "String does not exist in the system"}, status=status.HTTP_404_NOT_FOUND)
            
#         serializer = StringAnalysisSerializer(analysis_obj)
#         return Response(serializer.data, status=status.HTTP_200_OK)

#     def delete(self, request, string_value):
#         """Delete a specific string"""
#         try:
#             analysis_obj = self.get_object_by_value(string_value)
#         except:
#             return Response({"error": "String does not exist in the system"}, status=status.HTTP_404_NOT_FOUND)
        
#         analysis_obj.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)
    

# class StringNaturalLanguageFilterView(APIView):
#     """Natural language query filtering endpoint"""
    
#     def get(self, request):
#         original_query = request.query_params.get('query', None)

#         # need a query parameter to work with
#         if not original_query:
#             return Response(
#                 {"error": "Missing 'query' parameter"}, 
#                 status=status.HTTP_400_BAD_REQUEST
#             )
        
#         try:
#             # parse the natural language query
#             parsed_filters = parse_natural_language_query(original_query)
        
#         except ParseError as e:
#             # couldn't understand the query
#             return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
#         except ConflictError as e:
#             # conflicting requirements in query
#             return Response({"error": str(e)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
#         # apply the parsed filters
#         queryset = StringAnalysis.objects.all()
#         try:
#             if 'is_palindrome' in parsed_filters:
#                 queryset = queryset.filter(is_palindrome=parsed_filters['is_palindrome'])
            
#             if 'min_length' in parsed_filters:
#                 queryset = queryset.filter(length__gte=parsed_filters['min_length'])
            
#             if 'max_length' in parsed_filters:
#                 queryset = queryset.filter(length__lte=parsed_filters['max_length'])
            
#             if 'word_count' in parsed_filters:
#                 queryset = queryset.filter(word_count=parsed_filters['word_count'])
            
#             if 'contains_character' in parsed_filters:
#                 queryset = queryset.filter(value__contains=parsed_filters['contains_character'])
        
#         except Exception as e:
#             return Response({"error": f"Error applying filters: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#         # return results with interpretation details
#         serializer = StringAnalysisSerializer(queryset, many=True)
#         response_data = {
#             "data": serializer.data,
#             "count": queryset.count(),
#             "interpreted_query": {
#                 "original": original_query,
#                 "parsed_filters": parsed_filters
#             }
#         }
        
#         return Response(response_data, status=status.HTTP_200_OK)



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timezone

from .store import ANALYSIS_STORE
from .serializers import StringInputSerializer
from .analyzer import analyze_string
from .nlp_parser import parse_natural_language_query, ParseError, ConflictError

# Helper function to check filters against a single item
def item_matches_filters(item_props, filters):
    """Checks if a single item's properties match the applied filters."""
    
    # 1. is_palindrome
    if 'is_palindrome' in filters:
        if item_props['is_palindrome'] != filters['is_palindrome']:
            return False
    
    # 2. min_length
    if 'min_length' in filters:
        if item_props['length'] < filters['min_length']:
            return False
            
    # 3. max_length
    if 'max_length' in filters:
        if item_props['length'] > filters['max_length']:
            return False
            
    # 4. word_count
    if 'word_count' in filters:
        if item_props['word_count'] != filters['word_count']:
            return False
            
    # 5. contains_character
    if 'contains_character' in filters:
        # We need to check the original value, which isn't in 'props'
        # Let's pass the full item instead
        # This function signature is getting messy, let's refactor
        pass # We'll do this check inline in the view

    return True


class StringListCreateView(APIView):
    """
    Handles POST /strings (Create)
    Handles GET /strings (List and Filter)
    """

    def get(self, request):
        """
        Retrieves a list of string analyses, with optional filtering.
        """
        filters_applied = {}
        filtered_items = []

        try:
            # --- 1. Parse all query params ---
            is_palindrome_param = request.query_params.get('is_palindrome', None)
            min_length_param = request.query_params.get('min_length', None)
            max_length_param = request.query_params.get('max_length', None)
            word_count_param = request.query_params.get('word_count', None)
            contains_char_param = request.query_params.get('contains_character', None)
            
            # --- 2. Validate and build filters_applied dict ---
            if is_palindrome_param is not None:
                if is_palindrome_param.lower() == 'true':
                    filters_applied['is_palindrome'] = True
                elif is_palindrome_param.lower() == 'false':
                    filters_applied['is_palindrome'] = False
                else:
                    raise ValueError("Invalid value for 'is_palindrome'. Must be 'true' or 'false'.")
            
            if min_length_param is not None:
                filters_applied['min_length'] = int(min_length_param)
            if max_length_param is not None:
                filters_applied['max_length'] = int(max_length_param)
            if word_count_param is not None:
                filters_applied['word_count'] = int(word_count_param)
            if contains_char_param is not None:
                filters_applied['contains_character'] = contains_char_param

        except (ValueError, TypeError) as e:
            return Response({"error": f"Invalid query parameter: {e}"}, status=status.HTTP_400_BAD_REQUEST)

        # --- 3. Manually filter the items in our dictionary ---
        for value, item in ANALYSIS_STORE.items():
            props = item['properties']
            matches = True # Assume it matches until proven otherwise
            
            if 'is_palindrome' in filters_applied and props['is_palindrome'] != filters_applied['is_palindrome']:
                matches = False
            if 'min_length' in filters_applied and props['length'] < filters_applied['min_length']:
                matches = False
            if 'max_length' in filters_applied and props['length'] > filters_applied['max_length']:
                matches = False
            if 'word_count' in filters_applied and props['word_count'] != filters_applied['word_count']:
                matches = False
            if 'contains_character' in filters_applied and filters_applied['contains_character'] not in value:
                # Using 'in' is case-sensitive, like our original DB query
                # Use 'filters_applied['contains_character'].lower() not in value.lower()' for case-insensitive
                matches = False

            if matches:
                filtered_items.append(item)
        
        # Build the final response structure
        response_data = {
            "data": filtered_items,
            "count": len(filtered_items),
            "filters_applied": filters_applied
        }
        
        return Response(response_data, status=status.HTTP_200_OK)


    def post(self, request):
        """
        Creates/Analyzes a new string.
        """
        input_serializer = StringInputSerializer(data=request.data)
        
        if not input_serializer.is_valid():
            errors = input_serializer.errors
            if 'value' in errors and any(getattr(e, 'code', None) == 'invalid_type' for e in errors['value']):
                return Response(errors, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
            return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        value = input_serializer.validated_data.get('value')
        
        if not value:
            return Response({"error": "Invalid input: 'value' is required"}, status=status.HTTP_400_BAD_REQUEST)

        # 3. Check if this string *value* already exists in our store
        if value in ANALYSIS_STORE:
            return Response({"error": "String already exists in the system"}, status=status.HTTP_409_CONFLICT)

        # 4. Run the analysis logic
        properties = analyze_string(value)

        # 5. Create the new response object
        analysis_obj = {
            "id": properties['sha256_hash'],
            "value": value,
            "properties": properties,
            "created_at": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        }
        
        # 6. Save it in our in-memory store
        ANALYSIS_STORE[value] = analysis_obj
        
        # 7. Return the 201 Created response
        return Response(analysis_obj, status=status.HTTP_201_CREATED)


class StringDetailView(APIView):
    """
    Handles GET /strings/{string_value} and DELETE /strings/{string_value}
    """
    
    def get(self, request, string_value):
        """
        Retrieves a specific string analysis.
        """
        analysis_obj = ANALYSIS_STORE.get(string_value)
        
        if analysis_obj is None:
            return Response({"error": "String does not exist in the system"}, status=status.HTTP_404_NOT_FOUND)
            
        return Response(analysis_obj, status=status.HTTP_200_OK)

    def delete(self, request, string_value):
        """
        Deletes a specific string analysis.
        """
        if string_value not in ANALYSIS_STORE:
            return Response({"error": "String does not exist in the system"}, status=status.HTTP_404_NOT_FOUND)
        
        # Remove it from the dictionary
        del ANALYSIS_STORE[string_value]
        
        return Response(status=status.HTTP_204_NO_CONTENT)


class StringNaturalLanguageFilterView(APIView):
    """
    Handles GET /strings/filter-by-natural-language
    """
    
    def get(self, request):
        original_query = request.query_params.get('query', None)

        if not original_query:
            return Response({"error": "Missing 'query' parameter"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            parsed_filters = parse_natural_language_query(original_query)
        except ParseError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except ConflictError as e:
            return Response({"error": str(e)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        
        # --- Manually filter the items ---
        filtered_items = []
        for value, item in ANALYSIS_STORE.items():
            props = item['properties']
            matches = True # Assume it matches
            
            if 'is_palindrome' in parsed_filters and props['is_palindrome'] != parsed_filters['is_palindrome']:
                matches = False
            if 'min_length' in parsed_filters and props['length'] < parsed_filters['min_length']:
                matches = False
            if 'max_length' in parsed_filters and props['length'] > parsed_filters['max_length']:
                matches = False
            if 'word_count' in parsed_filters and props['word_count'] != parsed_filters['word_count']:
                matches = False
            if 'contains_character' in parsed_filters:
                # 'icontains' (case-insensitive)
                if parsed_filters['contains_character'].lower() not in value.lower():
                    matches = False

            if matches:
                filtered_items.append(item)
        
        # 4. Build the final response
        response_data = {
            "data": filtered_items,
            "count": len(filtered_items),
            "interpreted_query": {
                "original": original_query,
                "parsed_filters": parsed_filters
            }
        }
        
        return Response(response_data, status=status.HTTP_200_OK)