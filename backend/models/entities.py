from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False, default='supervisor') # hr_admin, supervisor, dept_coordinator, dept_head, safety_officer
    department = db.Column(db.String(80), nullable=True)
    plant_location = db.Column(db.String(80), default='Manesar Plant')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'department': self.department,
            'plant_location': self.plant_location,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(db.String(50), primary_key=True) # e.g. MSIL-EMP-1001, MSIL-FLX-2001
    full_name = db.Column(db.String(120), nullable=False, index=True)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    department = db.Column(db.String(80), nullable=False, index=True) # Welding, Assembly, Paint, Press, Powertrain, Quality, Logistics
    designation = db.Column(db.String(100), nullable=False)
    employment_type = db.Column(db.String(50), nullable=False, index=True) # Permanent, Flexi, Contractual
    experience_years = db.Column(db.Float, default=1.0)
    availability_status = db.Column(db.String(50), default='Available', index=True) # Available, Allocated, On Leave, In Shift
    shift = db.Column(db.String(30), default='Shift A') # Shift A, Shift B, Shift C, General
    plant_location = db.Column(db.String(80), default='Manesar Plant')
    hourly_rate = db.Column(db.Float, default=180.0)
    contractor_id = db.Column(db.String(50), db.ForeignKey('contractors.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    skills = db.relationship('EmployeeSkill', backref='employee', cascade='all, delete-orphan', lazy=True)
    allocations = db.relationship('FlexiAllocation', backref='employee', cascade='all, delete-orphan', lazy=True)
    attendance_records = db.relationship('Attendance', backref='employee', cascade='all, delete-orphan', lazy=True)
    compliance_records = db.relationship('ComplianceRecord', backref='employee', cascade='all, delete-orphan', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'department': self.department,
            'designation': self.designation,
            'employment_type': self.employment_type,
            'experience_years': self.experience_years,
            'availability_status': self.availability_status,
            'shift': self.shift,
            'plant_location': self.plant_location,
            'hourly_rate': self.hourly_rate,
            'contractor_id': self.contractor_id,
            'skills': [s.to_dict() for s in self.skills],
            'skills_list': [s.skill_name for s in self.skills],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class EmployeeSkill(db.Model):
    __tablename__ = 'employee_skills'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False, index=True)
    proficiency_level = db.Column(db.String(30), default='Intermediate') # Beginner, Intermediate, Expert, Master
    years_experience = db.Column(db.Float, default=1.0)
    is_primary = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'skill_name': self.skill_name,
            'proficiency_level': self.proficiency_level,
            'years_experience': self.years_experience,
            'is_primary': self.is_primary
        }


class FlexiAllocation(db.Model):
    __tablename__ = 'flexi_allocations'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False, index=True)
    from_department = db.Column(db.String(80), nullable=False)
    to_department = db.Column(db.String(80), nullable=False)
    shift = db.Column(db.String(30), default='Shift A')
    assigned_date = db.Column(db.Date, nullable=False)
    release_date = db.Column(db.Date, nullable=True)
    assigned_by = db.Column(db.String(120), nullable=True)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(30), default='Active') # Active, Completed, Cancelled

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.full_name if self.employee else '',
            'from_department': self.from_department,
            'to_department': self.to_department,
            'shift': self.shift,
            'assigned_date': self.assigned_date.isoformat() if self.assigned_date else None,
            'release_date': self.release_date.isoformat() if self.release_date else None,
            'assigned_by': self.assigned_by,
            'reason': self.reason,
            'status': self.status
        }


class Attendance(db.Model):
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    shift = db.Column(db.String(30), default='Shift A') # Shift A, Shift B, Shift C, General
    check_in_time = db.Column(db.String(10), nullable=True) # e.g. 05:55
    check_out_time = db.Column(db.String(10), nullable=True) # e.g. 14:35
    status = db.Column(db.String(30), default='Present', index=True) # Present, Absent, Late, Half Day, Overtime, On Leave
    hours_worked = db.Column(db.Float, default=8.0)
    overtime_hours = db.Column(db.Float, default=0.0)
    department = db.Column(db.String(80), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.full_name if self.employee else '',
            'date': self.date.isoformat() if self.date else None,
            'shift': self.shift,
            'check_in_time': self.check_in_time,
            'check_out_time': self.check_out_time,
            'status': self.status,
            'hours_worked': self.hours_worked,
            'overtime_hours': self.overtime_hours,
            'department': self.department or (self.employee.department if self.employee else '')
        }


class Contractor(db.Model):
    __tablename__ = 'contractors'
    
    id = db.Column(db.String(50), primary_key=True) # e.g. VEND-SIS-01
    agency_name = db.Column(db.String(150), nullable=False)
    contact_person = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    active_workers = db.Column(db.Integer, default=0)
    compliance_score = db.Column(db.Float, default=95.0) # Percentage e.g. 96.5%
    rating = db.Column(db.Float, default=4.5)
    status = db.Column(db.String(30), default='Active') # Active, Suspended, Under Review
    address = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    employees = db.relationship('Employee', backref='contractor', lazy=True)
    compliance_records = db.relationship('ComplianceRecord', backref='contractor', lazy=True)
    gate_passes = db.relationship('GatePass', backref='contractor', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'agency_name': self.agency_name,
            'contact_person': self.contact_person,
            'phone': self.phone,
            'email': self.email,
            'active_workers': self.active_workers,
            'compliance_score': self.compliance_score,
            'rating': self.rating,
            'status': self.status,
            'address': self.address,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class GatePass(db.Model):
    __tablename__ = 'gate_passes'
    
    id = db.Column(db.String(50), primary_key=True) # e.g. GP-2026-0819-01
    worker_name = db.Column(db.String(120), nullable=False)
    worker_type = db.Column(db.String(50), default='Contractual') # Flexi, Contractual, Visitor, Vendor Specialist
    employee_id = db.Column(db.String(50), nullable=True)
    contractor_id = db.Column(db.String(50), db.ForeignKey('contractors.id', ondelete='SET NULL'), nullable=True)
    department = db.Column(db.String(80), nullable=False)
    purpose = db.Column(db.String(255), nullable=False)
    request_date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    validity_from = db.Column(db.DateTime, nullable=False)
    validity_to = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(30), default='Pending', index=True) # Pending, Approved, Rejected, In Review, Expired
    current_stage = db.Column(db.Integer, default=1) # 1: Dept Coord, 2: Dept Head, 3: SCA/Compliance, 4: Vigilance, 5: Safety
    plant_gate = db.Column(db.String(50), default='Gate No. 3 (North)')
    escort_name = db.Column(db.String(120), nullable=True)
    created_by = db.Column(db.String(120), nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    approvals = db.relationship('GatePassApproval', backref='gate_pass', cascade='all, delete-orphan', lazy=True, order_by='GatePassApproval.stage_number')

    def to_dict(self):
        return {
            'id': self.id,
            'worker_name': self.worker_name,
            'worker_type': self.worker_type,
            'employee_id': self.employee_id,
            'contractor_id': self.contractor_id,
            'contractor_name': self.contractor.agency_name if self.contractor else 'N/A',
            'department': self.department,
            'purpose': self.purpose,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'validity_from': self.validity_from.isoformat() if self.validity_from else None,
            'validity_to': self.validity_to.isoformat() if self.validity_to else None,
            'status': self.status,
            'current_stage': self.current_stage,
            'plant_gate': self.plant_gate,
            'escort_name': self.escort_name,
            'created_by': self.created_by,
            'remarks': self.remarks,
            'approvals': [a.to_dict() for a in self.approvals],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class GatePassApproval(db.Model):
    __tablename__ = 'gate_pass_approvals'
    
    id = db.Column(db.Integer, primary_key=True)
    gate_pass_id = db.Column(db.String(50), db.ForeignKey('gate_passes.id', ondelete='CASCADE'), nullable=False, index=True)
    stage_number = db.Column(db.Integer, nullable=False) # 1 to 5
    stage_name = db.Column(db.String(100), nullable=False) # Dept Coordinator, Dept Head, SCA / Compliance, Vigilance, Safety
    approver_name = db.Column(db.String(120), nullable=True)
    approver_role = db.Column(db.String(80), nullable=True)
    status = db.Column(db.String(30), default='Pending') # Pending, Approved, Rejected, Skipped
    comments = db.Column(db.Text, nullable=True)
    action_date = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'gate_pass_id': self.gate_pass_id,
            'stage_number': self.stage_number,
            'stage_name': self.stage_name,
            'approver_name': self.approver_name,
            'approver_role': self.approver_role,
            'status': self.status,
            'comments': self.comments,
            'action_date': self.action_date.isoformat() if self.action_date else None
        }


class ComplianceRecord(db.Model):
    __tablename__ = 'compliance_records'
    
    id = db.Column(db.Integer, primary_key=True)
    contractor_id = db.Column(db.String(50), db.ForeignKey('contractors.id', ondelete='CASCADE'), nullable=True, index=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('employees.id', ondelete='SET NULL'), nullable=True, index=True)
    document_type = db.Column(db.String(100), nullable=False) # ESIC Challan, EPFO Proof, Labor License, Workmen Compensation, Police Verification, Medical Fitness, Safety Induction
    document_number = db.Column(db.String(100), nullable=True)
    issue_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date, nullable=False, index=True)
    verification_status = db.Column(db.String(30), default='Verified', index=True) # Verified, Expiring Soon, Expired, Action Required
    remarks = db.Column(db.Text, nullable=True)
    document_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'contractor_id': self.contractor_id,
            'contractor_name': self.contractor.agency_name if self.contractor else None,
            'employee_id': self.employee_id,
            'employee_name': self.employee.full_name if self.employee else None,
            'document_type': self.document_type,
            'document_number': self.document_number,
            'issue_date': self.issue_date.isoformat() if self.issue_date else None,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'verification_status': self.verification_status,
            'remarks': self.remarks,
            'document_url': self.document_url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class WorkforcePrediction(db.Model):
    __tablename__ = 'workforce_predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(80), nullable=False, index=True)
    prediction_date = db.Column(db.Date, nullable=False)
    shift = db.Column(db.String(30), default='Shift A')
    target_production_units = db.Column(db.Integer, nullable=False)
    expected_absenteeism_pct = db.Column(db.Float, default=5.0)
    predicted_headcount = db.Column(db.Integer, nullable=False)
    available_headcount = db.Column(db.Integer, nullable=False)
    workforce_gap = db.Column(db.Integer, nullable=False) # predicted - available
    status = db.Column(db.String(50), default='Balanced') # Shortage, Surplus, Balanced
    recommendation_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'department': self.department,
            'prediction_date': self.prediction_date.isoformat() if self.prediction_date else None,
            'shift': self.shift,
            'target_production_units': self.target_production_units,
            'expected_absenteeism_pct': self.expected_absenteeism_pct,
            'predicted_headcount': self.predicted_headcount,
            'available_headcount': self.available_headcount,
            'workforce_gap': self.workforce_gap,
            'status': self.status,
            'recommendation_notes': self.recommendation_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class AnomalyLog(db.Model):
    __tablename__ = 'anomaly_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.String(50), unique=True, nullable=False, index=True) # e.g. ANOM-2026-0819-01
    entity_type = db.Column(db.String(50), nullable=False) # Gate Pass, Attendance, Contractor, Flexi Worker, Shift Overtime
    entity_id = db.Column(db.String(50), nullable=False)
    anomaly_type = db.Column(db.String(100), nullable=False) # Overstay, Excessive Overtime, Absenteeism Spike, Unverified Entry
    severity = db.Column(db.String(30), default='Medium') # Critical, High, Medium, Low
    anomaly_score = db.Column(db.Float, default=-0.45) # Isolation Forest score
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default='Active') # Active, Under Investigation, Resolved
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    resolution_notes = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'incident_id': self.incident_id,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'anomaly_type': self.anomaly_type,
            'severity': self.severity,
            'anomaly_score': round(self.anomaly_score, 3) if self.anomaly_score else 0.0,
            'description': self.description,
            'status': self.status,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'resolution_notes': self.resolution_notes
        }
