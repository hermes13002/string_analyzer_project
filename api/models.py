# this would have been necessry if i was using a database that required complex relationships, but i am usign an in-memory db

from django.db import models

class StringAnalysis(models.Model):
    """
    Stores a string and its computed properties.
    """
    
    # the SHA256 hash will be the unique ID
    id = models.CharField(max_length=64, primary_key=True, editable=False)
    
    # this is the original string value. we add 'unique=True' to prevent any duplicates
    # and 'db_index=True' to make lookups by value fast.
    value = models.TextField(unique=True, db_index=True)
    
    # stored properties whcih are stored on the model to allow for easy database filtering
    length = models.IntegerField()
    is_palindrome = models.BooleanField()
    unique_characters = models.IntegerField()
    word_count = models.IntegerField()
    
    # using JSONField for storing the character frequency map
    character_frequency_map = models.JSONField()
    
    # timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        # a string representation for the admin panel
        return self.value