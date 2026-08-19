import os
import sys

# Set standard output encoding for windows console safety
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ml.demand_predictor import WorkforceDemandPredictor
from ml.skill_recommender import SkillRecommender
from ml.anomaly_detector import OperationalAnomalyDetector
from ml.resource_clusterer import ResourceClusterer

def train_all_models():
    models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'models'))
    os.makedirs(models_dir, exist_ok=True)
    print(f"[ML INFO] Training & Serializing Machine Learning Models to: {models_dir}")

    # 1. Demand Predictor (Random Forest)
    print("[1/4] Training Workforce Demand Predictor (Random Forest Regressor)...")
    demand_model = WorkforceDemandPredictor(models_dir=models_dir)
    demand_metrics = demand_model.train()
    print(f"      Demand Predictor Trained! R2 Score: {demand_metrics['r2_score']}, MAE: {demand_metrics['mae']}, RMSE: {demand_metrics['rmse']}")
    
    # 2. Skill Recommender (TF-IDF + Cosine Similarity)
    print("[2/4] Training Skill Recommender (TF-IDF Vectorizer + Cosine Similarity)...")
    skill_model = SkillRecommender(models_dir=models_dir)
    skill_model.train()
    print("      Skill Recommender Vocabulary and Vectors Serialized!")

    # 3. Anomaly Detector (Isolation Forest)
    print("[3/4] Training Operational Anomaly Detector (Isolation Forest)...")
    anomaly_model = OperationalAnomalyDetector(models_dir=models_dir)
    anomaly_model.train()
    print("      Anomaly Detector Fitted with Contamination=0.08!")

    # 4. Resource Clusterer (K-Means Clustering)
    print("[4/4] Training Resource Clusterer (K-Means Clustering k=4)...")
    clusterer = ResourceClusterer(models_dir=models_dir)
    clusterer.train()
    print(f"      K-Means Clusterer Fitted! Silhouette Score: {clusterer.metrics.get('silhouette_score')}")

    print("[ML SUCCESS] All 4 AI/ML Models trained, evaluated, and saved successfully to models/ directory.")

if __name__ == '__main__':
    train_all_models()
