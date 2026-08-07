import re

class Cleaner:
    def clean(self, data):
        """
        Normalizes whitespace, removes boilerplate from text fields.
        """
        if not data:
            return None
            
        cleaned_data = {}
        for key, value in data.items():
            if isinstance(value, str):
                # Replace multiple whitespace with a single space
                clean_val = re.sub(r'\s+', ' ', value)
                # Strip leading/trailing whitespace
                clean_val = clean_val.strip()
                cleaned_data[key] = clean_val
            else:
                cleaned_data[key] = value
                
        return cleaned_data
