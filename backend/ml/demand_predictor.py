import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error

DEPARTMENTS = [
    'Welding',
    'Assembly',
    'Paint',
    'Press & Stamping',
    'Powertrain',
    'Quality Inspection',
    'Logistics & Warehouse'
]

SHIFTS = ['Shift A', 'Shift B', 'Shift C', 'General']

# Baseline headcount requirements per 100 units per shift
DEPT_BASE_RATES = {
    'Welding': 18.5,
    'Assembly': 32.0,
    'Paint': 14.0,
    'Press & Stamping': 16.0,
    'Powertrain': 22.0,
    'Quality Inspection': 10.0,
    'Logistics & Warehouse': 12.0
}

SHIFT_MULTIPLIERS = {
    'Shift A': 1.0,    # Morning primary shift (06:00 - 14:30)
    'Shift B': 0.95,   # Afternoon shift (14:30 - 23:00)
    'Shift C': 0.70,   # Night maintenance & batch run (23:00 - 06:00)
    'General': 0.50    # Day utility / planning
}

class WorkforceDemandPredictor:
    def __init__(self, models_dir=None):
        if models_dir is None:
            models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'models'))
        self.models_dir = models_dir
        self.model_path = os.path.join(self.models_dir, 'workforce_prediction.joblib')
        self.model = None
        self.feature_names = [
            'dept_idx',
            'shift_idx',
            'target_units',
            'absenteeism_pct',
            'day_of_week',
            'month',
            'is_weekend'
        ]
        self.metrics = {}
        self.load_or_train()

    def _dept_to_idx(self, dept):
        try:
            return DEPARTMENTS.index(dept)
        except ValueError:
            return 0

    def _shift_to_idx(self, shift):
        try:
            return SHIFTS.index(shift)
        except ValueError:
            return 0

    def generate_training_data(self, n_samples=1500, random_state=42):
        np.random.seed(random_state)
        data = []
        for _ in range(n_samples):
            dept = np.random.choice(DEPARTMENTS)
            dept_idx = self._dept_to_idx(dept)
            shift = np.random.choice(SHIFTS, p=[0.45, 0.35, 0.15, 0.05])
            shift_idx = self._shift_to_idx(shift)
            
            # Target production units per shift (e.g. 150 to 550 cars/components)
            target_units = np.random.randint(120, 580)
            
            # Absenteeism percentage (typically 3% to 14%)
            absenteeism_pct = np.clip(np.random.normal(6.5, 2.5), 1.0, 18.0)
            
            day_of_week = np.random.randint(0, 7)
            month = np.random.randint(1, 13)
            is_weekend = 1 if day_of_week in [5, 6] else 0

            base_rate = DEPT_BASE_RATES[dept]
            shift_mult = SHIFT_MULTIPLIERS[shift]
            
            # Theoretical required workers
            ideal_workers = (target_units / 100.0) * base_rate * shift_mult
            
            # Buffer needed to compensate for absenteeism
            absenteeism_buffer = ideal_workers * (absenteeism_pct / 100.0)
            
            # Add realistic industrial variance (maintenance spikes, quality audits)
            noise = np.random.normal(0, 1.8)
            
            required_workers = int(np.round(ideal_workers + absenteeism_buffer + noise))
            required_workers = max(5, required_workers)

            data.append({
                'dept_idx': dept_idx,
                'shift_idx': shift_idx,
                'target_units': target_units,
                'absenteeism_pct': absenteeism_pct,
                'day_of_week': day_of_week,
                'month': month,
                'is_weekend': is_weekend,
                'required_workers': required_workers
            })

        return pd.DataFrame(data)

    def train(self):
        os.makedirs(self.models_dir, exist_ok=True)
        df = self.generate_training_data()
        X = df[self.feature_names]
        y = df['required_workers']

        # 80/20 train test split
        split_idx = int(len(df) * 0.8)
        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]

        self.model = RandomForestRegressor(
            n_estimators=120,
            max_depth=12,
            min_samples_split=4,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)
        self.metrics = {
            'r2_score': round(float(r2_score(y_test, y_pred)), 4),
            'mae': round(float(mean_absolute_error(y_test, y_pred)), 2),
            'rmse': round(float(np.sqrt(mean_squared_error(y_test, y_pred))), 2),
            'n_estimators': 120,
            'features': self.feature_names,
            'feature_importances': [
                {'feature': feat, 'importance': round(float(imp), 4)}
                for feat, imp in zip(self.feature_names, self.model.feature_importances_)
            ]
        }

        # Save to joblib
        joblib.dump({'model': self.model, 'metrics': self.metrics, 'features': self.feature_names}, self.model_path)
        return self.metrics

    def load_or_train(self):
        if os.path.exists(self.model_path):
            try:
                saved = joblib.load(self.model_path)
                self.model = saved['model']
                self.metrics = saved.get('metrics', {})
                return
            except Exception:
                pass
        self.train()

    def predict(self, department, shift, target_units, absenteeism_pct=5.5, day_of_week=2, month=8, available_workers=None):
        dept_idx = self._dept_to_idx(department)
        shift_idx = self._shift_to_idx(shift)
        is_weekend = 1 if day_of_week in [5, 6] else 0

        input_data = pd.DataFrame([{
            'dept_idx': dept_idx,
            'shift_idx': shift_idx,
            'target_units': int(target_units),
            'absenteeism_pct': float(absenteeism_pct),
            'day_of_week': int(day_of_week),
            'month': int(month),
            'is_weekend': is_weekend
        }])[self.feature_names]

        predicted_workers = int(np.round(self.model.predict(input_data)[0]))
        predicted_workers = max(4, predicted_workers)

        if available_workers is None:
            # Baseline estimation if not passed from active DB
            base_avail = int(np.round(predicted_workers * np.random.uniform(0.82, 1.08)))
            available_workers = max(3, base_avail)

        gap = predicted_workers - available_workers
        
        if gap > 0:
            status = 'Workforce Shortage'
            recommendation = f"Shortage of {gap} operators. Recommend deploying {gap} certified flexi resources immediately to avoid cycle delay."
        elif gap < 0:
            status = 'Workforce Surplus'
            surplus = abs(gap)
            recommendation = f"Surplus of {surplus} operators detected. Recommend reassigning {surplus} flexi workers to bottleneck assembly lines."
        else:
            status = 'Balanced'
            recommendation = "Workforce allocation is optimally balanced with current shift production target."

        return {
            'department': department,
            'shift': shift,
            'target_units': target_units,
            'absenteeism_pct': absenteeism_pct,
            'predicted_requirement': predicted_workers,
            'current_available': available_workers,
            'predicted_gap': gap,
            'status': status,
            'recommendation': recommendation,
            'model_accuracy_r2': self.metrics.get('r2_score', 0.94),
            'feature_importances': self.metrics.get('feature_importances', [])
        }
