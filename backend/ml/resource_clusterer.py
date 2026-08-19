import os
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

CLUSTER_PROFILES = {
    0: {
        'title': 'High-Skill Precision Specialists',
        'badge': 'Precision Specialist',
        'color': 'indigo',
        'description': 'Senior operators with deep expertise in 5-Axis CNC, Robotic Weld Calibration, CMM Metrology and Tool Maintenance.',
        'target_deployments': ['Welding Body Shop', 'Press & Tool Room', 'Powertrain Precision Line']
    },
    1: {
        'title': 'Multi-Line Assembly All-Rounders',
        'badge': 'Assembly All-Rounder',
        'color': 'blue',
        'description': 'Versatile flexi workers proficient across Trim, Chassis, Door Sub-Assembly and Pneumatic Torque Poka-Yoke systems.',
        'target_deployments': ['Main Vehicle Assembly Line', 'Trim & Hardware', 'Door Sub-assembly']
    },
    2: {
        'title': 'Heavy Machining & Foundry Operators',
        'badge': 'Heavy Ops Specialist',
        'color': 'amber',
        'description': 'Robust personnel trained in Heavy Stamping Presses, Die Loading, Engine Block Casting and Furnace Safety.',
        'target_deployments': ['Press Shop', 'Casting & Foundry', 'Stamping Line 1 & 2']
    },
    3: {
        'title': 'Fast-Track Logistics & Material Handlers',
        'badge': 'Logistics & 5S Champion',
        'color': 'emerald',
        'description': 'High-speed material runners certified in Forklift, AGV monitoring, JIT KANBAN sequencing and SAP Warehouse tracking.',
        'target_deployments': ['Central Warehouse', 'Line-side KANBAN Logistics', 'Dispatch Yard']
    }
}

class ResourceClusterer:
    def __init__(self, models_dir=None):
        if models_dir is None:
            models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'models'))
        self.models_dir = models_dir
        self.model_path = os.path.join(self.models_dir, 'resource_clusterer.joblib')
        self.model = None
        self.scaler = None
        self.n_clusters = 4
        self.feature_names = [
            'experience_years',
            'skill_count',
            'attendance_reliability',
            'hourly_rate'
        ]
        self.metrics = {}
        self.load_or_train()

    def generate_training_data(self, n_samples=800, random_state=42):
        np.random.seed(random_state)
        data = []
        for _ in range(n_samples):
            # Generate 4 natural archetype populations
            archetype = np.random.choice([0, 1, 2, 3], p=[0.25, 0.35, 0.20, 0.20])
            if archetype == 0: # Precision Specialists
                exp = np.random.uniform(4.0, 12.0)
                skills = np.random.randint(4, 8)
                rel = np.random.uniform(92.0, 99.5)
                rate = np.random.uniform(220.0, 320.0)
            elif archetype == 1: # Assembly All-rounders
                exp = np.random.uniform(2.0, 6.0)
                skills = np.random.randint(3, 6)
                rel = np.random.uniform(88.0, 97.0)
                rate = np.random.uniform(170.0, 230.0)
            elif archetype == 2: # Heavy Machinery
                exp = np.random.uniform(3.0, 9.0)
                skills = np.random.randint(2, 5)
                rel = np.random.uniform(86.0, 96.0)
                rate = np.random.uniform(190.0, 260.0)
            else: # Logistics & Material
                exp = np.random.uniform(1.0, 5.0)
                skills = np.random.randint(2, 4)
                rel = np.random.uniform(90.0, 98.0)
                rate = np.random.uniform(150.0, 200.0)

            data.append({
                'experience_years': exp,
                'skill_count': skills,
                'attendance_reliability': rel,
                'hourly_rate': rate
            })
        return pd.DataFrame(data)

    def train(self):
        os.makedirs(self.models_dir, exist_ok=True)
        df = self.generate_training_data()
        X = df[self.feature_names]

        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)

        self.model = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        self.model.fit(X_scaled)

        score = float(silhouette_score(X_scaled, self.model.labels_))
        self.metrics = {
            'silhouette_score': round(score, 4),
            'n_clusters': self.n_clusters,
            'features': self.feature_names
        }

        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'metrics': self.metrics,
            'features': self.feature_names
        }, self.model_path)

    def load_or_train(self):
        if os.path.exists(self.model_path):
            try:
                saved = joblib.load(self.model_path)
                self.model = saved['model']
                self.scaler = saved['scaler']
                self.metrics = saved.get('metrics', {})
                return
            except Exception:
                pass
        self.train()

    def predict_cluster(self, worker_features):
        """
        worker_features: dict with experience_years, skill_count, attendance_reliability, hourly_rate
        """
        feat_df = pd.DataFrame([{
            'experience_years': float(worker_features.get('experience_years', 2.0)),
            'skill_count': int(worker_features.get('skill_count', len(worker_features.get('skills_list', [])) or 3)),
            'attendance_reliability': float(worker_features.get('attendance_reliability', 95.0)),
            'hourly_rate': float(worker_features.get('hourly_rate', 180.0))
        }])[self.feature_names]

        scaled = self.scaler.transform(feat_df)
        cluster_id = int(self.model.predict(scaled)[0])
        profile = CLUSTER_PROFILES.get(cluster_id, CLUSTER_PROFILES[0])

        return {
            'cluster_id': cluster_id,
            'cluster_name': profile['title'],
            'cluster_badge': profile['badge'],
            'badge_color': profile['color'],
            'description': profile['description'],
            'target_deployments': profile['target_deployments']
        }

    def cluster_workers(self, worker_list):
        """
        Cluster a list of employee records and summarize breakdown
        """
        clustered = []
        cluster_counts = {0: 0, 1: 0, 2: 0, 3: 0}

        for w in worker_list:
            c_info = self.predict_cluster(w)
            cid = c_info['cluster_id']
            cluster_counts[cid] += 1
            clustered.append({
                **w,
                'cluster_info': c_info
            })

        cluster_summary = []
        for cid, profile in CLUSTER_PROFILES.items():
            cluster_summary.append({
                'cluster_id': cid,
                'title': profile['title'],
                'badge': profile['badge'],
                'color': profile['color'],
                'description': profile['description'],
                'target_deployments': profile['target_deployments'],
                'worker_count': cluster_counts[cid]
            })

        return {
            'workers': clustered,
            'summary': cluster_summary,
            'silhouette_score': self.metrics.get('silhouette_score', 0.62)
        }
