"""Original sklearn binary report; optional dependencies imported on demand."""
def classification_metrics(y, probabilities):
    import numpy as np
    from sklearn.metrics import accuracy_score, f1_score, recall_score, roc_auc_score, average_precision_score, confusion_matrix
    p = np.asarray(probabilities)
    def metrics(y,p):
        pred=(p>=.5).astype(int)
        return dict(accuracy=accuracy_score(y,pred),macro_f1=f1_score(y,pred,average='macro'),scam_recall=recall_score(y,pred),roc_auc=roc_auc_score(y,p),average_precision=average_precision_score(y,p),confusion=confusion_matrix(y,pred,labels=[0,1]).tolist())
    return metrics(y, p)

