from bson import ObjectId
from datetime import datetime
import json

class MongoJSONEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        if isinstance(o, datetime):
            return o.isoformat()
        return super().default(o)

def serialize_doc(doc):
    """Serialize via JSON round-trip — catches every nested ObjectId."""
    return json.loads(json.dumps(doc, cls=MongoJSONEncoder))