"""Train a frozen ViT image classifier from original photos only. Run from backend."""
import io, re, zipfile, json, random, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
import torch, timm
from safetensors.torch import load_file
from sklearn.metrics import classification_report
from ml.constants import DISEASES
from ml.preprocessing import preprocess_pil

root = Path("data/research")
torch.set_num_threads(3)
torch.manual_seed(42)
rng = random.Random(42)
net = timm.create_model("vit_tiny_patch16_224", num_classes=0)
weights = load_file(str(root / "vit.safetensors"))
net.load_state_dict({k:v for k,v in weights.items() if not k.startswith("head.")})
net.eval()
folders = ["Monkeypox","Chickenpox","Measles","Cowpox","HFMD","FU-ringworm","BA-impetigo","scabies"]
rows, seen = [], set()
for i, folder in enumerate(folders):
    archive = "viral" if i < 5 else "skin" if i < 7 else "scabies"
    groups = {}
    with zipfile.ZipFile(root / (archive+".zip")) as z:
        for name in sorted(z.namelist()):
            if "/"+folder+"/" not in name: continue
            stem = Path(name).stem
            if i < 5 and not re.fullmatch(r"[A-Z]+_\d+_\d+",stem): continue
            if i == 7 and ".rf." in stem: continue
            try:
                img = Image.open(io.BytesIO(z.read(name))).convert("RGB")
            except OSError: continue
            sig = hashlib.sha256(img.resize((64,64)).tobytes()).digest()
            if sig in seen: continue
            seen.add(sig)
            group = stem.split("_")[1] if i < 5 else stem
            groups.setdefault(group, []).append((archive,name))
    keys = sorted(groups)
    rng.shuffle(keys)
    assert len(keys) >= 10, (folder,len(keys))
    for j,key in enumerate(keys):
        for archive,name in groups[key]:
            rows.append(dict(archive=archive,name=name,label=i,group=key,test=j<round(.2*len(keys))))
    print(folder,len(keys),sum(r["label"]==i for r in rows),flush=True)
(root/"manifest.json").write_text(json.dumps(rows,indent=1))
archives = {a: zipfile.ZipFile(root/(a+".zip")) for a in ("viral","skin","scabies")}
features = []
with torch.no_grad():
    for k in range(0,len(rows),16):
        batch = [preprocess_pil(Image.open(io.BytesIO(archives[r["archive"]].read(r["name"]))),224)[0] for r in rows[k:k+16]]
        features.append(net(torch.cat(batch)))
        if k%160==0: print("encoded",k,flush=True)
x = torch.cat(features)
y = torch.tensor([r["label"] for r in rows])
test = torch.tensor([r["test"] for r in rows])
head = torch.nn.Linear(x.size(1),len(folders))
opt = torch.optim.AdamW(head.parameters(), lr=.005, weight_decay=.05)
for _ in range(120):
    loss = torch.nn.functional.cross_entropy(head(x[~test]),y[~test],weight=1/y[~test].bincount().float(),label_smoothing=.05)
    opt.zero_grad();loss.backward();opt.step()
report = classification_report(y[test].numpy(),head(x[test]).argmax(1).numpy(),target_names=DISEASES,output_dict=True,zero_division=0)
print(report,flush=True)
(root/"metrics.json").write_text(json.dumps(report,indent=2))
torch.save(dict(backbone=net.state_dict(),head=head.state_dict(),labels=DISEASES), "ml/checkpoints/photos.pt")
