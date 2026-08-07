import json
import os
import datetime

class Structurer:
    def __init__(self, output_path="output/records.jsonl"):
        self.output_path = output_path
        # Ensure output directory exists
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)

    def write_record(self, data):
        """
        Formats data into a structured schema and appends to a JSONL file.
        """
        if not data:
            return False
            
        record = {
            "url": data.get("url", ""),
            "title": data.get("title", ""),
            "content": data.get("body", ""),
            "metadata": {
                "description": data.get("description", "")
            },
            "scraped_at": datetime.datetime.utcnow().isoformat() + "Z"
        }
        
        try:
            with open(self.output_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")
            return True
        except Exception as e:
            import logging
            logging.getLogger(__name__).error(f"Failed to write record: {e}")
            return False
