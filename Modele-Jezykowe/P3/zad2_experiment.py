import os, json
os.environ['HF_HUB_OFFLINE']='1'
os.environ['OPENBLAS_NUM_THREADS']='4'
import numpy as np, torch
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler, FunctionTransformer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
import common, zad2
from pathlib import Path

texts,y,tr,val,test=common.load_reviews()
dev=np.r_[tr,val]; texts=[texts[i] for i in dev]; y=y[dev]
cache=Path('.cache'); cache.mkdir(exist_ok=True)
file=cache/'p32-dev-pooling.npz'
if not file.exists():
    tok,model=common.load_herbert(); out={k:[] for k in ['cls','mean','max','early','last4']}
    for i in range(0,len(texts),16):
        inputs=tok(texts[i:i+16],padding=True,truncation=True,max_length=256,return_tensors='pt').to(common.DEVICE)
        with torch.inference_mode(): h=model(**inputs,output_hidden_states=True).hidden_states
        mask=inputs['attention_mask'].unsqueeze(-1).bool()
        def mean(a): return (a*mask).sum(1)/mask.sum(1)
        vals={'cls':h[-1][:,0], 'mean':mean(h[-1]), 'max':h[-1].masked_fill(~mask, float('-inf')).max(1).values, 'early':mean(h[-4]), 'last4':mean(torch.stack(h[-4:]).mean(0))}
        for k,v in vals.items(): out[k].append(v.cpu().numpy())
        print('HerBERT',min(i+16,len(texts)),flush=True)
    np.savez_compressed(file,**{k:np.concatenate(v) for k,v in out.items()})
    del model,tok
bert=dict(np.load(file))
file=cache/'p32-dev-lm.npz'
if not file.exists():
    tok,model=common.load_papuga(); features={}
    for name,prompts in [('original',['Pozytywna recenzja:\n','Negatywna recenzja:\n']),('alternative',['To jest dobra opinia:\n','To jest zła opinia:\n']),('neutral',['Recenzja:\n'])]:
        zad2.PROMPTS=prompts; features[name]=zad2.lm_features(texts,tok,model); print('LM',name,flush=True)
    np.savez_compressed(file,**features)
    del model,tok
lm=dict(np.load(file)); cv=StratifiedKFold(5,shuffle=True,random_state=42)
results=[]
def score(name,X,c=1,split=None,weight=1):
    steps=[StandardScaler()]
    if split is not None:
        factors=np.r_[np.ones(split),np.full(X.shape[1]-split,weight)]
        steps.append(FunctionTransformer(lambda a:a*factors))
    pipe=make_pipeline(*steps,LogisticRegression(C=c,max_iter=2000,random_state=42))
    scores=cross_val_score(pipe,X,y,cv=cv,scoring='accuracy',n_jobs=1)
    results.append(dict(name=name,C=c,weight=weight,accuracy=float(scores.mean()),folds=scores.tolist()))
    print(results[-1],flush=True)
for name,X in bert.items(): score('bert-'+name,X)
for name,X in [('original',lm['original']),('alternative',lm['alternative']),('neutral-relative',np.c_[lm['original']-lm['neutral'],lm['neutral']]),('all',np.c_[lm['original'],lm['alternative'],lm['neutral']])]: score('lm-'+name,X)
best=max((r for r in results if r['name'].startswith('bert-')),key=lambda r:r['accuracy'])['name'][5:]
for name,Xlm in [('original',lm['original']),('all',np.c_[lm['original'],lm['alternative'],lm['neutral']])]:
    X=np.c_[bert[best],Xlm]
    for c in (.01,.1,1,10):
        for w in (.5,1,2): score('combined-'+best+'-'+name,X,c,bert[best].shape[1],w)
Path('dev-results.json').write_text(json.dumps({'n':len(y),'cv':'5-fold stratified, shuffled seed 42','best_bert':best,'results':results},indent=2),encoding='utf8')
