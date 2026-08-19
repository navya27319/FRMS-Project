import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

class OperationalAnomalyDetector:
    def __init__(self, models_dir=None):
        if models_dir is None:
            models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'models'))
        self.models_dir = models_dir
        self.model_path = os.path.join(self.models_dir, 'anomaly_detector.joblib')
        self.model = None
        self.contamination = 0.08  # ~8% operational anomalies expected in manufacturing
        self.feature_names = [
            'duration_hours',
            'overstay_ratio',
            'overtime_hours',
            'checkin_hour_offset',
            'consecutive_shifts',
            'contractor_compliance_score',
            'dept_absenteeism_pct'
        ]
        self.load_or_train()

    def generate_training_data(self, n_samples=1000, random_state=42):
        np.random.seed(random_state)
        # Normal operational distribution
        n_normal = int(n_samples * (1 - self.contamination))
        normal_data = {
            'duration_hours': np.random.normal(8.0, 1.2, n_normal).clip(4.0, 10.0),
            'overstay_ratio': np.random.normal(1.0, 0.08, n_normal).clip(0.8, 1.25),
            'overtime_hours': np.random.exponential(0.8, n_normal).clip(0.0, 3.5),
            'checkin_hour_offset': np.random.normal(0.0, 0.25, n_normal).clip(-0.5, 0.5),
            'consecutive_shifts': np.random.choice([1, 1, 1, 2], n_normal),
            'contractor_compliance_score': np.random.normal(94.0, 4.0, n_normal).clip(85.0, 100.0),
            'dept_absenteeism_pct': np.random.normal(5.5, 1.8, n_normal).clip(2.0, 9.5)
        }

        # Anomalous operational distributions (overstay, massive overtime, compliance breach, absenteeism surge)
        n_anom = n_samples - n_normal
        anom_data = {
            'duration_hours': np.random.choice([16.5, 22.0, 1.2, 18.0, 24.5], n_anom),
            'overstay_ratio': np.random.uniform(1.8, 3.5, n_anom),
            'overtime_hours': np.random.uniform(5.5, 9.0, n_anom),
            'checkin_hour_offset': np.random.choice([-4.5, 3.5, 5.0], n_anom),
            'consecutive_shifts': np.random.choice([3, 4], n_anom),
            'contractor_compliance_score': np.random.uniform(45.0, 72.0, n_anom),
            'dept_absenteeism_pct': np.random.uniform(16.0, 32.0, n_anom)
        }

        df_normal = pd.DataFrame(normal_data)
        df_anom = pd.DataFrame(anom_data)
        df = pd.concat([df_normal, df_anom], ignore_index=True)
        return df

    def train(self):
        os.makedirs(self.models_dir, exist_ok=True)
        df = self.generate_training_data()
        X = df[self.feature_names]

        self.model = IsolationForest(
            n_estimators=100,
            contamination=self.contamination,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X)
        joblib.dump({'model': self.model, 'features': self.feature_names}, self.model_path)

    def load_or_train(self):
        if os.path.exists(self.model_path):
            try:
                saved = joblib.load(self.model_path)
                self.model = saved['model']
                return
            except Exception:
                pass
        self.train()

    def detect(self, record):
        """
        record: dict containing feature values or subset
        """
        feat_dict = {
            'duration_hours': float(record.get('duration_hours', 8.0)),
            'overstay_ratio': float(record.get('overstay_ratio', 1.0)),
            'overtime_hours': float(record.get('overtime_hours', 0.0)),
            'checkin_hour_offset': float(record.get('checkin_hour_offset', 0.0)),
            'consecutive_shifts': int(record.get('consecutive_shifts', 1)),
            'contractor_compliance_score': float(record.get('contractor_compliance_score', 95.0)),
            'dept_absenteeism_pct': float(record.get('dept_absenteeism_pct', 5.0))
        }

        input_df = pd.DataFrame([feat_dict])[self.feature_names]
        prediction = self.model.predict(input_df)[0] # -1 for anomaly, 1 for normal
        score = float(self.model.score_samples(input_df)[0]) # lower score = more anomalous

        is_anomaly = (prediction == -1)
        
        # Calculate severity and reasons
        reasons = []
        severity = "Low"
        
        if feat_dict['overstay_ratio'] > 1.6:
            reasons.append(f"Gate pass overstay ratio is {feat_dict['overstay_ratio']:.1f}x approved duration")
            severity = "High" if feat_dict['overstay_ratio'] < 2.2 else "Critical"

        if feat_dict['overtime_hours'] > 4.5:
            reasons.append(f"Excessive continuous overtime ({feat_dict['overtime_hours']:.1f}h) violates factory safety limit")
            severity = "High"

        if feat_dict['contractor_compliance_score'] < 75.0:
            reasons.append(f"Contractor compliance health ({feat_dict['contractor_compliance_score']:.1f}%) is below statutory threshold")
            severity = "Critical"

        if feat_dict['dept_absenteeism_pct'] > 15.0:
            reasons.append(f"Abnormal department absenteeism surge ({feat_dict['dept_absenteeism_pct']:.1f}%)")
            severity = "High"

        if feat_dict['consecutive_shifts'] >= 3:
            reasons.append(f"Worker logged {feat_dict['consecutive_shifts']} consecutive shifts without mandatory 16h rest")
            severity = "Critical"

        if not reasons and is_anomaly:
            reasons.append(f"Multivariate operational pattern deviation (isolation score: {score:.3f})")
            severity = "Medium"

        return {
            'is_anomaly': bool(is_anomaly or len(reasons) > 0),
            'anomaly_score': round(score, 4),
            'severity': severity if (is_anomaly or len(reasons) > 0) else "Normal",
            'reasons': reasons,
            'details': feat_dict
        }
