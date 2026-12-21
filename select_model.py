"""Model choice using DEV data only. The sealed test sets are not touched here."""
import numpy as np, warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import balanced_accuracy_score as bal
from .data import load
from .core import features
class Match:
    def fit(s,X,y): s.X,s.y=X,np.asarray(y); return s
    def predict(s,X): return s.y[(X@s.X.T).argmax(1)]
MODELS={"library match":lambda:Match(),"logistic":lambda:LogisticRegression(C=.01,class_weight="balanced",max_iter=3000),
"svm":lambda:SVC(C=10,class_weight="balanced"),"lda":lambda:LDA(solver="lsqr",shrinkage="auto"),
"trees":lambda:ExtraTreesClassifier(400,class_weight="balanced",n_jobs=2,random_state=0)}
if __name__=="__main__":
    X,m=load(); d=((m.split=="dev")&m.label.notna()).to_numpy(); X,m=X[d],m[d].reset_index(drop=True); y=m.label.to_numpy(object)
    print(m.groupby(["label","study"]).size().unstack(fill_value=0).to_string())
    print(f"{'features':10}{'model':15}{'new-lab':>9}{'5-fold':>9}{'mean':>8}")
    for dv in (0,1,2):
        F=features(X,dv)
        for n,mk in MODELS.items():
            lo=[]
            for s in m.study.unique():
                te=(m.study==s).to_numpy().copy(); te&=np.isin(y,np.unique(y[~te])); p=mk().fit(F[m.study!=s],y[m.study!=s]).predict(F[te]); lo.append(bal(y[te],p))
            cv=np.empty(len(y),object)
            for a,b in StratifiedKFold(5,shuffle=True,random_state=0).split(F,y): cv[b]=mk().fit(F[a],y[a]).predict(F[b])
            k=(m.study!="villegas").to_numpy(); c=bal(y[k],cv[k])
            print(f"deriv {dv}   {n:15}{np.mean(lo):9.3f}{c:9.3f}{(np.mean(lo)+c)/2:8.3f}  {np.round(lo,2)}",flush=True)
