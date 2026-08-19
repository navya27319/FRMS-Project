import os
import joblib
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SkillRecommender:
    def __init__(self, models_dir=None):
        if models_dir is None:
            models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'models'))
        self.models_dir = models_dir
        self.model_path = os.path.join(self.models_dir, 'skill_recommender.joblib')
        self.vectorizer = None
        self.load_or_train()

    def _preprocess(self, text):
        if not text or not isinstance(text, str):
            return ""
        # Lowercase, clean punctuation
        text = text.lower()
        text = re.sub(r'[^a-zA-Z0-9\s\+]', ' ', text)
        return " ".join(text.split())

    def train(self, corpus=None):
        os.makedirs(self.models_dir, exist_ok=True)
        if corpus is None:
            # Industrial skill terminology corpus for automotive manufacturing (MSIL)
            corpus = [
                "Robotic MIG TIG Welding Spot Welding Ultrasonic Inspection Weld Fixtures ISO 3834",
                "CNC Milling Turning 5 Axis CNC Programming G-Code CAD CAM Precision Machining",
                "Automotive Body Assembly Trim Line Chassis Sub Assembly Pneumatic Torque Tools Poka-Yoke",
                "Automated Paint Shop Robotic Spray Gun Primer Electro-Deposition CED Coat Baking Oven 5S",
                "Engine Assembly Powertrain Transmission Gearbox Valve Clearance Dyno Testing",
                "Press Shop Stamping Hydraulic Press Progressive Die Tool Maintenance Blanking Sheet Metal",
                "Quality Inspection CMM Coordinate Measuring Machine Metrology Gauge R&R Six Sigma SPC",
                "Forklift Operation Warehousing Material Handling SAP Inventory Logistics Automated Guided Vehicle AGV",
                "Industrial Electrical Maintenance PLC Siemens Allen Bradley Automation Troubleshooting SCADA",
                "Safety & EHS Compliance Hazard Identification PPE Audit OSHA 18001 Work Permit Lockout Tagout LOTO",
                "Battery Pack Assembly Electric Vehicle EV High Voltage Safety BMS Calibration Insulation Resistance",
                "Plastic Injection Moulding Extrusion Thermoforming Bumper Trim Mould Setup Cycle Optimization"
            ]

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words='english',
            min_df=1
        )
        self.vectorizer.fit(corpus)
        joblib.dump({'vectorizer': self.vectorizer}, self.model_path)

    def load_or_train(self):
        if os.path.exists(self.model_path):
            try:
                saved = joblib.load(self.model_path)
                self.vectorizer = saved['vectorizer']
                return
            except Exception:
                pass
        self.train()

    def recommend(self, job_requirement_text, candidates, top_n=10):
        """
        candidates is a list of dicts with:
        {
            'id': 'MSIL-FLX-2001',
            'full_name': 'Ramesh Kumar',
            'department': 'Welding',
            'experience_years': 4.5,
            'skills_list': ['Robotic Welding', 'Spot Welding', 'TIG Welding'],
            'availability_status': 'Available',
            'shift': 'Shift A',
            'hourly_rate': 190.0
        }
        """
        if not candidates:
            return []

        cleaned_job = self._preprocess(job_requirement_text)
        if not cleaned_job:
            return []

        # Vectorize job requirement
        job_vec = self.vectorizer.transform([cleaned_job])

        # Prepare candidate text profiles
        candidate_texts = []
        for c in candidates:
            skills_str = " ".join(c.get('skills_list', []))
            dept_str = c.get('department', '')
            designation_str = c.get('designation', '')
            exp_str = f"{c.get('experience_years', 1.0)} years experience in {dept_str}"
            combined = f"{dept_str} {designation_str} {skills_str} {exp_str}"
            candidate_texts.append(self._preprocess(combined))

        candidate_vecs = self.vectorizer.transform(candidate_texts)
        scores = cosine_similarity(job_vec, candidate_vecs)[0]

        # Extract search keywords from job requirement for highlighted match
        job_tokens = set(cleaned_job.split())

        ranked = []
        for i, score in enumerate(scores):
            c = candidates[i]
            match_pct = float(score * 100)
            
            # Additional small boost based on experience relevance
            exp = float(c.get('experience_years', 1.0))
            exp_factor = min(15.0, exp * 2.0)
            adjusted_score = min(99.0, match_pct + (exp_factor * 0.15))
            
            if adjusted_score >= 75:
                recommendation = "Highly Suitable"
                suitability_color = "emerald"
            elif adjusted_score >= 55:
                recommendation = "Suitable"
                suitability_color = "blue"
            elif adjusted_score >= 35:
                recommendation = "Moderate Match"
                suitability_color = "amber"
            else:
                recommendation = "Low Match"
                suitability_color = "slate"

            # Identify matching skill badges
            matched_skills = []
            for skill in c.get('skills_list', []):
                skill_cleaned = self._preprocess(skill)
                for word in skill_cleaned.split():
                    if word in job_tokens and word not in ['and', 'in', 'of', 'for', 'with']:
                        matched_skills.append(skill)
                        break

            ranked.append({
                'employee_id': c.get('id'),
                'full_name': c.get('full_name'),
                'department': c.get('department'),
                'designation': c.get('designation'),
                'employment_type': c.get('employment_type', 'Flexi'),
                'experience_years': c.get('experience_years'),
                'availability_status': c.get('availability_status'),
                'shift': c.get('shift'),
                'hourly_rate': c.get('hourly_rate', 180.0),
                'skills': c.get('skills_list', []),
                'matched_skills': list(set(matched_skills)),
                'matching_score': round(adjusted_score, 1),
                'raw_cosine_score': round(float(score), 4),
                'recommendation': recommendation,
                'suitability_color': suitability_color
            })

        # Sort descending by score
        ranked.sort(key=lambda x: x['matching_score'], reverse=True)
        return ranked[:top_n]
