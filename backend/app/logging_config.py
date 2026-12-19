import json,logging
class JsonFormatter(logging.Formatter):
    def format(self,record):
        return json.dumps({'level':record.levelname,'event':record.getMessage(),'logger':record.name,**{k:getattr(record,k) for k in ('model_id','path','error_type') if hasattr(record,k)}})
def configure():
    handler=logging.StreamHandler();handler.setFormatter(JsonFormatter())
    logger=logging.getLogger('app');logger.handlers=[handler];logger.setLevel(logging.INFO);logger.propagate=False
