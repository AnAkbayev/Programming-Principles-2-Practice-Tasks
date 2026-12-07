import json, os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SETTINGS=ROOT/"settings.json"
DEFAULT={"snake_color":[80,210,120],"grid":True,"sound":True}
DB_CONFIG={"host":os.getenv("SNAKE_DB_HOST","localhost"),"port":int(os.getenv("SNAKE_DB_PORT","5432")),"dbname":os.getenv("SNAKE_DB_NAME","snake_game"),"user":os.getenv("SNAKE_DB_USER","postgres"),"password":os.getenv("SNAKE_DB_PASSWORD","")}
def load_settings():
    try: data=json.loads(SETTINGS.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError): data=DEFAULT.copy()
    if not isinstance(data,dict): data=DEFAULT.copy()
    c=data.get("snake_color",[80,210,120])
    if not isinstance(c,list) or len(c)!=3 or any(not isinstance(v,int) or not 0<=v<=255 for v in c): c=[80,210,120]
    return {"snake_color":c,"grid":bool(data.get("grid",True)),"sound":bool(data.get("sound",True))}
def save_settings(s): SETTINGS.write_text(json.dumps(s,indent=2),encoding="utf-8")
