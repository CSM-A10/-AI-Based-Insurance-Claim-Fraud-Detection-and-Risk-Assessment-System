"""Requires private original research source; publishes aggregate figures only."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,average_precision_score,roc_auc_score,confusion_matrix,roc_curve,precision_recall_curve
import argparse
parser=argparse.ArgumentParser(description='Reconcile saved research probabilities and regenerate aggregate figures; never retrain.')
parser.add_argument('original',type=Path,help='Privately extracted Insurance_Fraud_Detection directory with lawfully held dataset')
parser.add_argument('--output-root',type=Path,default=Path(__file__).resolve().parents[2])
args=parser.parse_args();original=args.original;root=args.output_root;out=root/'research/results/verified';out.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(original/'01_Dataset/fraud_oracle.csv')
assert df.shape==(15420,33);assert df.FraudFound_P.value_counts().to_dict()=={0:14497,1:923}
summary={'rows':len(df),'columns':len(df.columns),'class_counts':{str(k):int(v) for k,v in df.FraudFound_P.value_counts().items()},'fraud_prevalence':float(df.FraudFound_P.mean()),'years':sorted(df.Year.unique().tolist()),'missing_cells':int(df.isna().sum().sum()),'dataset_sha256':hashlib.sha256((original/'01_Dataset/fraud_oracle.csv').read_bytes()).hexdigest()}
(out/'dataset_audit.json').write_text(json.dumps(summary,indent=2))
metrics=pd.read_csv(original/'07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv')
prob=pd.read_csv(original/'05_Calibration_Risk/all_test_probabilities.csv');y=prob.actual_label_for_research_evaluation_only
assert len(y)==2313 and y.sum()==138
curves=[];records=[]
for _,r in metrics.iterrows():
 p=prob[f'{r.model}__{r.probability_method}'];pred=(p>=r.selected_threshold).astype(int)
 values={'accuracy':accuracy_score(y,pred),'precision':precision_score(y,pred),'recall':recall_score(y,pred),'f1':f1_score(y,pred),'average_precision':average_precision_score(y,p),'roc_auc':roc_auc_score(y,p)}
 for k,v in values.items():assert abs(v-r[k])<1e-10,(r.model,k,v,r[k])
 tn,fp,fn,tp=confusion_matrix(y,pred).ravel();record=r.to_dict();record.update(split='test',n=2313,true_negative=int(tn),false_positive=int(fp),false_negative=int(fn),true_positive=int(tp),false_negative_rate=float(fn/(fn+tp)),source='07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv');records.append(record)
 fpr,tpr,_=roc_curve(y,p);precision,recall,_=precision_recall_curve(y,p)
 for kind,a,b in [('ROC',fpr,tpr),('PR',recall,precision)]:
  curves.extend({'model':r.model,'curve':kind,'x':float(x),'y':float(z)} for x,z in zip(a,b))
verified=pd.DataFrame(records);verified.to_csv(out/'final_test_metrics.csv',index=False);pd.DataFrame(curves).to_csv(out/'curve_coordinates.csv',index=False)
# All chart inputs are aggregate data; raw rows/labels never enter the public tree.
df.Age.value_counts(bins=15,sort=False).rename_axis('age_bin').reset_index(name='claims').assign(age_bin=lambda d:d.age_bin.astype(str)).to_csv(out/'age_distribution.csv',index=False)
df.isna().sum().rename_axis('feature').reset_index(name='missing').to_csv(out/'missing_values.csv',index=False)
figures=[]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.grid':True,'grid.alpha':.15})
labels={'logistic_regression':'Logistic regression','random_forest':'Random forest','xgboost_standard':'Standard XGBoost','xgboost_class_weighted':'Weighted XGBoost','ann_baseline':'ANN baseline','ann_smotenc':'ANN + SMOTENC','ann_cost_sensitive':'Cost-sensitive ANN'}
colors=['#476577','#739080','#bc9034','#8b713b','#907e94','#a6a17d','#596787']
def save(fig,name,title,source,caption,interpretation):
 number=len(figures)+1;fig.suptitle(f'Figure {number}. {title}',fontsize=13,fontweight='bold');fig.tight_layout(rect=(0,0,1,.96));fig.savefig(out/(name+'.png'),dpi=170,bbox_inches='tight');plt.close(fig)
 figures.append({'number':number,'file':name+'.png','title':title,'source':source,'caption':caption,'interpretation':interpretation})
fig,ax=plt.subplots(figsize=(7,4));ax.bar(['Genuine','Reported fraud'],[14497,923],color=[colors[0],colors[2]]);ax.set_ylabel('Claims (count)');ax.set_xlabel('Recorded target class');save(fig,'01_class_distribution','Historical target distribution','01_Dataset/fraud_oracle.csv','All 15,420 historical records; aggregate counts independently checked.','Fraud prevalence is 5.99%; an always-genuine prediction attains about 94% accuracy but zero fraud recall.')
fig,ax=plt.subplots(figsize=(10,4));ax.bar(df.columns,df.isna().sum(),color=colors[0]);ax.tick_params(axis='x',rotation=90);ax.set_ylabel('Missing cells (count)');ax.set_xlabel('Original feature');save(fig,'02_missing_values','CSV missing-value audit','01_Dataset/fraud_oracle.csv','Pandas-recognized missing cells, before semantic data-quality corrections.','Zero missing cells does not establish that sentinel or ambiguous category values are meaningful.')
fig,ax=plt.subplots(figsize=(7,4));ax.hist(df.Age,bins=15,color=colors[0],edgecolor='white');ax.set_xlabel('Recorded age (years)');ax.set_ylabel('Claims (count)');save(fig,'03_age_distribution','Recorded driver age distribution','01_Dataset/fraud_oracle.csv','Aggregate histogram of original Age values.','The low end includes potentially ambiguous zero ages; domain review remains necessary.')
for metric,label in [('accuracy','Accuracy'),('precision','Fraud precision'),('recall','Fraud recall'),('f1','Fraud F1'),('average_precision','Average precision (AP)'),('roc_auc','ROC-AUC')]:
 fig,ax=plt.subplots(figsize=(9,4));ax.barh([labels[x] for x in verified.model],verified[metric],color=colors);ax.set_xlim(0,1);ax.set_xlabel(label+' (fraction)');ax.set_ylabel('Model');save(fig,'comparison_'+metric,label+' on held-out test data','07_Results_Reports/06_Final_Evaluation/selected_method_seven_model_comparison.csv','2,313 test records; each model uses its validation-selected calibration method and threshold. AP is not trapezoidal PR-AUC.','Operating thresholds differ by model; accuracy alone does not measure useful fraud capture.')
fig,axes=plt.subplots(2,4,figsize=(13,7))
for ax,(_,r) in zip(axes.flat,verified.iterrows()):
 matrix=np.array([[r.true_negative,r.false_positive],[r.false_negative,r.true_positive]],dtype=int);ax.imshow(matrix,cmap='YlOrBr');ax.set_title(labels[r.model]);ax.set_xticks([0,1],['Genuine','Fraud']);ax.set_yticks([0,1],['Genuine','Fraud']);ax.set_xlabel('Predicted');ax.set_ylabel('Actual')
 for (i,j),v in np.ndenumerate(matrix):ax.text(j,i,str(v),ha='center',va='center',color='white' if v>1000 else '#222222')
axes.flat[-1].axis('off');save(fig,'confusion_matrices','Test confusion matrices at selected thresholds','05_Calibration_Risk/all_test_probabilities.csv + saved selected thresholds','Counts are recomputed from saved probabilities without retraining; TN/FP/FN/TP also appear in final_test_metrics.csv.','False positives create investigation burden; false negatives represent missed reported fraud.')
for kind in ['ROC','PR']:
 fig,ax=plt.subplots(figsize=(8,6))
 for (_,r),color in zip(verified.iterrows(),colors):
  points=pd.DataFrame(curves);points=points[(points.model==r.model)&(points.curve==kind)];ax.plot(points.x,points.y,label=labels[r.model],color=color)
 ax.set_xlabel('False-positive rate' if kind=='ROC' else 'Fraud recall');ax.set_ylabel('True-positive rate' if kind=='ROC' else 'Fraud precision');ax.legend(fontsize=8);save(fig,'curve_'+kind,kind+' curves on held-out test data','05_Calibration_Risk/all_test_probabilities.csv','Saved probability curves; no model refit. Aggregate curve coordinates are provided.','PR behavior directly reflects minority-class precision/recall tradeoffs; the selected operating point is only one point on a curve.')
history=pd.read_csv(original/'07_Results_Reports/04_ANN/ann_training_histories.csv');fig,axes=plt.subplots(1,2,figsize=(12,4))
for experiment,group in history.groupby(['experiment','architecture']):
 for ax,metric in zip(axes,['loss','accuracy']):
  ax.plot(group.epoch,group[metric],label='/'.join(experiment)+' train');ax.plot(group.epoch,group['val_'+metric],linestyle='--',label='/'.join(experiment)+' validation');ax.set_xlabel('Epoch');ax.set_ylabel(metric)
for ax in axes:ax.legend(fontsize=5)
save(fig,'ann_histories','Recorded ANN training and validation histories','07_Results_Reports/04_ANN/ann_training_histories.csv','Historical candidate-run logs, not a claim that every curve corresponds to the final packaged ANN.','Training/validation divergence motivates early stopping; candidate history must be matched to its architecture and run.')
cal=pd.read_csv(original/'07_Results_Reports/05_Calibration_Risk/calibration_selection_comparison.csv');xgb=cal[cal.model=='xgboost_standard'];xgb.to_csv(out/'xgboost_validation_calibration.csv',index=False)
for metric,label in [('brier_score','Brier score'),('log_loss','Log loss'),('ece_10_equal_width','ECE (10 equal-width bins)')]:
 fig,ax=plt.subplots(figsize=(7,4));ax.bar(xgb.method,xgb[metric],color=colors[:3]);ax.set_xlabel('Probability method');ax.set_ylabel(label);save(fig,'calibration_'+metric,'XGBoost validation-selection '+label,'07_Results_Reports/05_Calibration_Risk/calibration_selection_comparison.csv','1,157 validation-selection records; lower is better, each metric assesses a different aspect.','Original minimizes Brier, Platt minimizes log loss, and isotonic minimizes ECE; no method is universally best.')
bins=pd.read_csv(original/'07_Results_Reports/05_Calibration_Risk/reliability_bins.csv');fig,ax=plt.subplots(figsize=(7,5))
for method,g in bins[bins.model=='xgboost_standard'].groupby('method'):ax.plot(g.mean_probability,g.observed_fraction,marker='o',label=method)
ax.plot([0,1],[0,1],'--',color='gray',label='Perfect calibration');ax.set_xlabel('Mean predicted fraud probability');ax.set_ylabel('Observed fraud frequency');ax.legend();save(fig,'reliability','XGBoost test reliability diagram','07_Results_Reports/05_Calibration_Risk/reliability_bins.csv','Notebook 05 constructs these bins from y_test; this figure is test evidence, not calibration-selection validation.','Sparse high-probability bins can be unstable; compare probability quality across several metrics.')
importance=pd.read_csv(original/'06_SHAP_Explainability/all_model_shap_importance.csv');print('SHAP columns',importance.columns.tolist())
sub=importance[importance.model=='xgboost_standard'].sort_values('mean_absolute_shap',ascending=False).head(12)
fig,ax=plt.subplots(figsize=(11,5));ax.barh(sub.feature.iloc[::-1],sub.mean_absolute_shap.iloc[::-1],color=colors[2]);ax.set_xlabel('Mean absolute SHAP contribution (explainer output units)');ax.set_ylabel('Transformed feature');save(fig,'shap_global','Original XGBoost global SHAP importance','06_SHAP_Explainability/all_model_shap_importance.csv','Original saved research explanation sample; consult explainer metadata for output space.','Importance describes model associations, not causal effects or proof of fraud.')
risk=pd.read_csv(original/'07_Results_Reports/05_Calibration_Risk/risk_category_distribution.csv');fig,ax=plt.subplots(figsize=(7,4));ax.bar(risk.category,risk.claims,color=colors[:len(risk)]);ax.set_ylabel('Claims (count)');ax.set_xlabel('Operational risk category');save(fig,'risk_distribution','Saved selected-model risk distribution','07_Results_Reports/05_Calibration_Risk/risk_category_distribution.csv','Historical test-set operational categories, not live application counts.','Risk bands differ from the model-specific Review threshold; low category does not imply genuine status.')
(out/'figure_manifest.json').write_text(json.dumps(figures,indent=2))
text='# Verified figures and provenance\n\nGenerated from saved evidence, without retraining. Validation and test figures are explicitly distinguished. Row-level source files remain private because dataset redistribution rights are unverified.\n\n'
for f in figures:text+=f"## Figure {f['number']}. {f['title']}\n\n![{f['title']}]({f['file']})\n\n{f['caption']}\n\n**Source in original ZIP:** `{f['source']}`.\n\n**Interpretation:** {f['interpretation']}\n\n"
text+='## Original SHAP summary plots\n\nThe original seven-model summary/beeswarm plots are retained under ../../explainability/. These are historical research outputs, including offline ANN explanations; they do not establish ANN explanation support in the application. Local row-level waterfall figures and SHAP samples are withheld.\n'
(out/'README.md').write_text(text)
print('Metrics independently reconciled for all seven models; generated',len(figures),'figures; dataset',summary)

with (out/"README.md").open("a") as gallery:
 gallery.write('\n\n## Figure20. Archived XGBoost SHAP summary\n\n![Original XGBoost SHAP beeswarm](../../explainability/xgboost_standard_beeswarm.png)\n\nSource:06_SHAP_Explainability/xgboost_standard_beeswarm.png, original notebook06. The horizontal axis shows signed SHAP impact; rows are transformed features and color indicates feature values as shown in the original legend. This archived figure remains unchanged and is separate from the19 newly generated aggregate figures. Model associations are not causal evidence and do not enable online ANN SHAP.\n')
