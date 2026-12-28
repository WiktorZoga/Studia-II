import os,json
os.environ['HF_HUB_OFFLINE']='1'
os.environ['OPENBLAS_NUM_THREADS']='4'
import numpy as np,torch
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix
import common,zad2
from pathlib import Path
texts,y,tr,val,test=common.load_reviews(); dev=np.r_[tr,val]
tok,model=common.load_herbert(); rows=[]
for i in range(0,len(test),16):
    inputs=tok([texts[j] for j in test[i:i+16]],padding=True,truncation=True,max_length=256,return_tensors='pt').to(common.DEVICE)
    with torch.inference_mode(): h=model(**inputs,output_hidden_states=True).hidden_states[-4]
    mask=inputs['attention_mask'].unsqueeze(-1); rows.append(((h*mask).sum(1)/mask.sum(1)).cpu().numpy())
testbert=np.concatenate(rows); del tok,model
tok,model=common.load_papuga(); testlm=zad2.lm_features([texts[j] for j in test],tok,model)
trainbert=np.load('.cache/p32-dev-pooling.npz')['early']; trainlm=np.load('.cache/p32-dev-lm.npz')['original']
train=np.c_[trainbert,trainlm]; holdout=np.c_[testbert,testlm]
scaler=StandardScaler().fit(train); train=scaler.transform(train); holdout=scaler.transform(holdout)
train[:,-2:]*=2; holdout[:,-2:]*=2
clf=LogisticRegression(C=.01,max_iter=2000,random_state=42).fit(train,y[dev]); pred=clf.predict(holdout)
acc=accuracy_score(y[test],pred)
result={'configuration':'masked mean hidden_states[-4], original two LM prompts, standardized LM weight 2, logistic regression C=0.01','dev_cv_accuracy':0.89375,'correct':int((pred==y[test]).sum()),'n':len(test),'accuracy':acc,'f1':f1_score(y[test],pred),'confusion_matrix_labels':[0,1],'confusion_matrix':confusion_matrix(y[test],pred,labels=[0,1]).tolist(),'bonus_formula':20*(acc-.85)}
Path('final-result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
