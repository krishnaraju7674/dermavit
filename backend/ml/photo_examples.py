"""Prepare reviewed example files from the photo training manifest."""
from PIL import Image
import json,io,zipfile
from pathlib import Path
base=Path("data/research")
rows=json.loads((base/"manifest.json").read_text())
source=Path("../frontend/src/examples.json")
examples=json.loads(source.read_text())
credits=["Research examples. Converted to PNG and resized. Symptoms are illustrative.",
"Viral: borhan2003, MCVSLD, CC BY-NC-SA 4.0 https://www.kaggle.com/datasets/borhan2003/multi-class-viral-skin-lesion-dataset-mcvsld https://creativecommons.org/licenses/by-nc-sa/4.0/",
"Skin: subirbiswas19, listed as CC0 https://www.kaggle.com/datasets/subirbiswas19/skin-disease-dataset",
"Scabies: jakariyanayeem, CC BY-NC-SA 3.0 https://www.kaggle.com/datasets/jakariyanayeem/scabies-and-healthy-image-dataset https://creativecommons.org/licenses/by-nc-sa/3.0/"]
for i,j in enumerate([2,0,2,0,0,0,2,1]):
 r=[x for x in rows if x["label"]==i and x["test"]][j]
 im=Image.open(io.BytesIO(zipfile.ZipFile(base/(r["archive"]+".zip")).read(r["name"]))).convert("RGB")
 im.thumbnail((448,448))
 dest=Path("../frontend/public/examples")/("photo-"+Path(examples[i]["image"]).name.removeprefix("photo-"))
 im.save(dest)
 examples[i]["image"]="/examples/"+dest.name
 credits.append(dest.name+" : "+r["archive"]+" / "+r["name"])
Path("../frontend/public/examples/sources.txt").write_text("\n".join(credits))
source.write_text(json.dumps(examples,indent=2))
print(len(rows),sum(not x['test'] for x in rows))
for k,v in json.loads((base/"metrics.json").read_text()).items():
 if isinstance(v,dict):print(k,round(v["recall"],2))
