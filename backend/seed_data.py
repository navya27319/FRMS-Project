import os
import sys
from datetime import datetime, timedelta, date
import random

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.models.entities import (
    db, User, Employee, EmployeeSkill, FlexiAllocation,
    Attendance, Contractor, GatePass, GatePassApproval,
    ComplianceRecord, WorkforcePrediction, AnomalyLog
)
from flask import Flask

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

FIRST_NAMES = [
    "Rajesh", "Amit", "Suresh", "Vikram", "Pooja", "Sunil", "Anil", "Deepak", "Rohan", "Manish",
    "Praveen", "Sandeep", "Ajay", "Kavita", "Ramesh", "Dinesh", "Gaurav", "Nitin", "Sachin", "Neeraj",
    "Mohit", "Ashok", "Vikas", "Harish", "Pankaj", "Rohit", "Tarun", "Arun", "Manoj", "Sanjay",
    "Anand", "Vinod", "Kishore", "Navin", "Rahul", "Sumit", "Devendra", "Bhupendra", "Rakesh", "Vijay",
    "Sunita", "Meena", "Rekha", "Rani", "Geeta", "Anjali", "Jyoti", "Priyanka", "Suman", "Mamta"
]

LAST_NAMES = [
    "Sharma", "Verma", "Singh", "Yadav", "Gupta", "Kumar", "Patel", "Mishra", "Chauhan", "Joshi",
    "Reddy", "Nair", "Saxena", "Choudhary", "Malhotra", "Aggarwal", "Bhardwaj", "Pandey", "Rawat", "Tomar"
]

DEPARTMENTS = [
    "Welding",
    "Assembly",
    "Paint",
    "Press & Stamping",
    "Powertrain",
    "Quality Inspection",
    "Logistics & Warehouse"
]

SHIFTS = ["Shift A", "Shift B", "Shift C", "General"]

SKILLS_BY_DEPT = {
    "Welding": [
        ("Robotic Welding", "Expert"), ("Spot Welding", "Intermediate"), ("MIG Welding", "Expert"),
        ("TIG Welding", "Intermediate"), ("Weld Fixture Alignment", "Intermediate"), ("Ultrasonic Weld Testing", "Expert")
    ],
    "Assembly": [
        ("Trim Line Assembly", "Expert"), ("Chassis Mounting", "Intermediate"), ("Torque Poka-Yoke", "Expert"),
        ("Door Sub-Assembly", "Intermediate"), ("Pneumatic Tool Operation", "Expert"), ("5S & Kaizen", "Master")
    ],
    "Paint": [
        ("Robotic Spray Gun Operation", "Expert"), ("Primer Application", "Intermediate"), ("Electro-Deposition (CED)", "Master"),
        ("Clear Coat Finishing", "Expert"), ("Baking Oven Monitoring", "Intermediate"), ("Paint Defect Analysis", "Expert")
    ],
    "Press & Stamping": [
        ("Hydraulic Press Operation", "Expert"), ("Progressive Die Setup", "Master"), ("Sheet Metal Blanking", "Intermediate"),
        ("Die Maintenance", "Expert"), ("Stamping Quality Check", "Intermediate"), ("Crane Operation", "Intermediate")
    ],
    "Powertrain": [
        ("Engine Sub-Assembly", "Expert"), ("Transmission Assembly", "Master"), ("Valve Clearance Setting", "Expert"),
        ("Dyno Test Cell Operation", "Intermediate"), ("Leakage Testing", "Expert"), ("Precision Torque Calibration", "Master")
    ],
    "Quality Inspection": [
        ("CMM Metrology", "Master"), ("Visual Inspection", "Expert"), ("Gauge R&R Analysis", "Expert"),
        ("Six Sigma SPC", "Intermediate"), ("Final Car Acceptance (PDI)", "Master"), ("Non-Destructive Testing (NDT)", "Expert")
    ],
    "Logistics & Warehouse": [
        ("Forklift Operation", "Expert"), ("SAP Inventory Management", "Expert"), ("AGV Route Handling", "Intermediate"),
        ("Line-Side KANBAN Feeding", "Expert"), ("Dock Management", "Intermediate"), ("5S Warehousing", "Master")
    ]
}

CONTRACTORS_DATA = [
    {
        "id": "VEND-SIS-01",
        "agency_name": "SIS Manpower & Security Services Pvt Ltd",
        "contact_person": "Ravinder Pal Singh",
        "phone": "+91 98112 34501",
        "email": "msil.contract@sisindia.com",
        "compliance_score": 98.5,
        "rating": 4.8,
        "status": "Active",
        "address": "Plot 42, Sector 18, Gurugram, Haryana"
    },
    {
        "id": "VEND-TLI-02",
        "agency_name": "TeamLease Industrial Services Limited",
        "contact_person": "Alok Mathur",
        "phone": "+91 98112 34502",
        "email": "operations.north@teamlease.com",
        "compliance_score": 96.0,
        "rating": 4.6,
        "status": "Active",
        "address": "Tower B, Cyber City, DLF Phase 2, Gurugram"
    },
    {
        "id": "VEND-QSC-03",
        "agency_name": "Quess Corp Manufacturing Solutions",
        "contact_person": "Siddharth Kaushik",
        "phone": "+91 98112 34503",
        "email": "automotive.workforce@quesscorp.com",
        "compliance_score": 94.2,
        "rating": 4.5,
        "status": "Active",
        "address": "Industrial Area, Phase 1, Manesar, Haryana"
    },
    {
        "id": "VEND-LNT-04",
        "agency_name": "L&T Precision Manpower & Technical Services",
        "contact_person": "Kishore Narang",
        "phone": "+91 98112 34504",
        "email": "industrial.staffing@lnttech.com",
        "compliance_score": 99.0,
        "rating": 4.9,
        "status": "Active",
        "address": "Udyog Vihar Phase IV, Gurugram"
    },
    {
        "id": "VEND-BFM-05",
        "agency_name": "Bharat Forge Industrial Labor Solutions",
        "contact_person": "Manmohan Joshi",
        "phone": "+91 98112 34505",
        "email": "staffing@bharatforgeworkforce.com",
        "compliance_score": 91.5,
        "rating": 4.3,
        "status": "Active",
        "address": "Sector 8, IMT Manesar, Gurugram"
    },
    {
        "id": "VEND-APX-06",
        "agency_name": "Apex Industrial Engineering Support Services",
        "contact_person": "Vikas Ahluwalia",
        "phone": "+91 98112 34506",
        "email": "contact@apexindustrial.in",
        "compliance_score": 88.0,
        "rating": 4.1,
        "status": "Under Review",
        "address": "Old Delhi Gurgaon Road, Gurugram"
    }
]

def seed_database():
    app = create_app()
    with app.app_context():
        print("[SEED INFO] Recreating database tables...")
        db.drop_all()
        db.create_all()

        print("[SEED INFO] Seeding default system users with role-based credentials...")
        users = [
            User(
                username="admin",
                email="admin.hr@maruti.co.in",
                full_name="Rajiv Chopra",
                role="hr_admin",
                department="Human Resources",
                plant_location="Manesar Plant"
            ),
            User(
                username="supervisor",
                email="supervisor.weld@maruti.co.in",
                full_name="Virender Sehgal",
                role="supervisor",
                department="Welding",
                plant_location="Manesar Plant"
            ),
            User(
                username="dept_coord",
                email="coord.assembly@maruti.co.in",
                full_name="Meenakshi Sundaram",
                role="dept_coordinator",
                department="Assembly",
                plant_location="Manesar Plant"
            ),
            User(
                username="dept_head",
                email="head.production@maruti.co.in",
                full_name="Dr. Arvind Swaminathan",
                role="dept_head",
                department="Powertrain",
                plant_location="Manesar Plant"
            ),
            User(
                username="safety_officer",
                email="safety.compliance@maruti.co.in",
                full_name="Col. R.K. Bhardwaj",
                role="safety_officer",
                department="Safety & EHS",
                plant_location="Manesar Plant"
            )
        ]
        for u in users:
            u.set_password("admin123")
            db.session.add(u)

        print("[SEED INFO] Seeding contractor agencies...")
        contractors = []
        for c_data in CONTRACTORS_DATA:
            contractor = Contractor(**c_data)
            db.session.add(contractor)
            contractors.append(contractor)

        db.session.commit()

        print("[SEED INFO] Seeding 65 realistic MSIL manufacturing workers...")
        random.seed(42)
        employees = []
        emp_counter = 1001

        for i in range(65):
            fn = random.choice(FIRST_NAMES)
            ln = random.choice(LAST_NAMES)
            name = f"{fn} {ln}"
            dept = random.choice(DEPARTMENTS)
            
            # Distribution: 40% Flexi, 35% Contractual, 25% Permanent
            roll = random.random()
            if roll < 0.40:
                emp_type = "Flexi"
                emp_id = f"MSIL-FLX-{emp_counter}"
                designation = f"Flexi {dept} Operator"
                contractor = None
                rate = random.choice([175.0, 185.0, 195.0, 210.0])
            elif roll < 0.75:
                emp_type = "Contractual"
                emp_id = f"MSIL-CNT-{emp_counter}"
                designation = f"Contractual {dept} Technician"
                contractor = random.choice(contractors)
                rate = random.choice([155.0, 165.0, 175.0, 180.0])
            else:
                emp_type = "Permanent"
                emp_id = f"MSIL-EMP-{emp_counter}"
                designation = f"Senior {dept} Specialist"
                contractor = None
                rate = random.choice([250.0, 280.0, 320.0, 350.0])

            emp_counter += 1
            exp = round(random.uniform(1.2, 11.5), 1)
            status = random.choice(["Available", "Available", "Allocated", "In Shift", "On Leave"])
            shift = random.choice(SHIFTS)
            plant = "Manesar Plant" if i % 2 == 0 else "Gurugram Plant"

            emp = Employee(
                id=emp_id,
                full_name=name,
                email=f"{fn.lower()}.{ln.lower()}{random.randint(10,99)}@maruti-contractor.in" if emp_type != "Permanent" else f"{fn.lower()}.{ln.lower()}@maruti.co.in",
                phone=f"+91 9{random.randint(700000000, 999999999)}",
                department=dept,
                designation=designation,
                employment_type=emp_type,
                experience_years=exp,
                availability_status=status,
                shift=shift,
                plant_location=plant,
                hourly_rate=rate,
                contractor_id=contractor.id if contractor else None
            )
            db.session.add(emp)
            employees.append(emp)

            # Add 2-4 realistic skills
            dept_skills = SKILLS_BY_DEPT.get(dept, SKILLS_BY_DEPT["Assembly"])
            selected_skills = random.sample(dept_skills, min(len(dept_skills), random.randint(2, 4)))
            
            # Also add cross-department flexi skills for flexi resources
            if emp_type == "Flexi":
                other_dept = random.choice([d for d in DEPARTMENTS if d != dept])
                cross_skill = random.choice(SKILLS_BY_DEPT[other_dept])
                if cross_skill not in selected_skills:
                    selected_skills.append(cross_skill)

            for idx, (s_name, prof) in enumerate(selected_skills):
                skill = EmployeeSkill(
                    employee_id=emp_id,
                    skill_name=s_name,
                    proficiency_level=prof,
                    years_experience=round(max(0.8, exp * random.uniform(0.5, 1.0)), 1),
                    is_primary=(idx == 0)
                )
                db.session.add(skill)

        db.session.commit()

        # Update active workers count for contractors
        for c in contractors:
            c.active_workers = Employee.query.filter_by(contractor_id=c.id).count()
        db.session.commit()

        print("[SEED INFO] Seeding active Flexi Allocations...")
        flexi_workers = [e for e in employees if e.employment_type == "Flexi"]
        for idx, fw in enumerate(flexi_workers[:12]):
            target_dept = random.choice([d for d in DEPARTMENTS if d != fw.department])
            alloc = FlexiAllocation(
                employee_id=fw.id,
                from_department=fw.department,
                to_department=target_dept,
                shift=fw.shift,
                assigned_date=datetime.utcnow().date() - timedelta(days=random.randint(1, 10)),
                release_date=datetime.utcnow().date() + timedelta(days=random.randint(3, 14)),
                assigned_by="Virender Sehgal (Plant Supervisor)",
                reason="Workforce demand spike on Assembly Line 2 - Production Surge",
                status="Active"
            )
            fw.availability_status = "Allocated"
            db.session.add(alloc)

        print("[SEED INFO] Seeding 30-day Attendance Logs...")
        today = datetime.utcnow().date()
        for day_offset in range(14):
            log_date = today - timedelta(days=day_offset)
            for emp in employees[:35]: # Sample subset for rapid seed
                roll = random.random()
                if roll < 0.84:
                    att_status = "Present"
                    cin = "05:55" if emp.shift == "Shift A" else ("14:25" if emp.shift == "Shift B" else "22:50")
                    cout = "14:35" if emp.shift == "Shift A" else ("23:05" if emp.shift == "Shift B" else "06:10")
                    hours = 8.5
                    ot = random.choice([0.0, 0.0, 0.0, 1.5, 2.0])
                elif roll < 0.92:
                    att_status = "Late"
                    cin = "06:25" if emp.shift == "Shift A" else "15:00"
                    cout = "14:30"
                    hours = 7.5
                    ot = 0.0
                elif roll < 0.97:
                    att_status = "Absent"
                    cin = None
                    cout = None
                    hours = 0.0
                    ot = 0.0
                else:
                    att_status = "On Leave"
                    cin = None
                    cout = None
                    hours = 0.0
                    ot = 0.0

                att = Attendance(
                    employee_id=emp.id,
                    date=log_date,
                    shift=emp.shift,
                    check_in_time=cin,
                    check_out_time=cout,
                    status=att_status,
                    hours_worked=hours,
                    overtime_hours=ot,
                    department=emp.department
                )
                db.session.add(att)

        print("[SEED INFO] Seeding 5-Stage Gate Passes and approval audit trails...")
        gatepass_purposes = [
            "Emergency Maintenance of KUKA Robotic Weld Arm (Line 4)",
            "Specialized Die Polish & Calibration on 2000T Stamping Press",
            "Paint Shop Baking Oven Burner Thermal Inspection & Audit",
            "Temporary Flexi Deployment for Swift Dzire Production Surge",
            "High Voltage Battery Pack Insulation Calibration & Testing",
            "Material Dispatch & JIT Sequencing Logistics Overflow",
            "Periodic Statutory Boiler & Compressed Air Tank Safety Audit",
            "Quarterly Precision CMM Calibration and Master Gauge R&R"
        ]

        stage_names = [
            "Department Coordinator",
            "Department Head",
            "SCA / Compliance",
            "Vigilance",
            "Safety"
        ]
        approver_roles = [
            "Department Coordinator",
            "Department Head",
            "SCA / Compliance Officer",
            "Vigilance Officer",
            "Safety & EHS Manager"
        ]
        approver_names = [
            "Meenakshi Sundaram",
            "Dr. Arvind Swaminathan",
            "Col. R.K. Bhardwaj",
            "S.K. Deshmukh",
            "A.K. Singhal"
        ]

        for gp_idx in range(1, 26):
            gp_id = f"GP-2026-08{gp_idx:02d}"
            contractor = random.choice(contractors)
            dept = random.choice(DEPARTMENTS)
            purpose = random.choice(gatepass_purposes)
            worker_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            
            # Determine stage distribution
            stage = random.choice([1, 2, 3, 4, 5, 5, 5])
            if stage == 5 and random.random() < 0.7:
                gp_status = "Approved"
            elif random.random() < 0.15:
                gp_status = "Rejected"
            elif random.random() < 0.25:
                gp_status = "In Review"
            else:
                gp_status = "Pending"

            req_date = today - timedelta(days=random.randint(0, 7))
            val_from = datetime.combine(req_date, datetime.min.time()) + timedelta(hours=6)
            val_to = val_from + timedelta(hours=random.choice([8, 12, 24, 72]))

            gp = GatePass(
                id=gp_id,
                worker_name=worker_name,
                worker_type=random.choice(["Contractual", "Flexi", "Vendor Specialist"]),
                employee_id=None,
                contractor_id=contractor.id,
                department=dept,
                purpose=purpose,
                request_date=req_date,
                validity_from=val_from,
                validity_to=val_to,
                status=gp_status,
                current_stage=stage,
                plant_gate=random.choice(["Gate No. 1 (Main/Admin)", "Gate No. 3 (North Logistics)", "Gate No. 4 (Vendor Material)"]),
                escort_name="Ramesh Chander (Line In-charge)",
                created_by="Meenakshi Sundaram (Dept Coordinator)",
                remarks="Verified biometric identity & valid safety gear available."
            )
            db.session.add(gp)

            # Generate stage approvals
            for s_num in range(1, 6):
                if s_num < stage or (s_num == stage and gp_status == "Approved"):
                    st_status = "Approved"
                    st_comment = f"Stage {s_num} verified and approved as per standard MSIL industrial operating procedure."
                    st_date = datetime.combine(req_date, datetime.min.time()) + timedelta(hours=2 * s_num)
                elif s_num == stage and gp_status == "Rejected":
                    st_status = "Rejected"
                    st_comment = "Mandatory ESIC / Safety Induction certificate expired or missing."
                    st_date = datetime.combine(req_date, datetime.min.time()) + timedelta(hours=2 * s_num)
                elif s_num == stage:
                    st_status = "Pending"
                    st_comment = "Awaiting review and signature."
                    st_date = None
                else:
                    st_status = "Pending"
                    st_comment = "Pending prior stage clearance."
                    st_date = None

                approval = GatePassApproval(
                    gate_pass_id=gp_id,
                    stage_number=s_num,
                    stage_name=stage_names[s_num - 1],
                    approver_name=approver_names[s_num - 1],
                    approver_role=approver_roles[s_num - 1],
                    status=st_status,
                    comments=st_comment,
                    action_date=st_date
                )
                db.session.add(approval)

        print("[SEED INFO] Seeding Statutory Compliance Records...")
        doc_types = [
            "ESIC Monthly Challan",
            "EPFO Statutory Proof",
            "Contract Labor License (Form VI)",
            "Workmen Compensation Insurance",
            "Police Verification Certificate",
            "Medical Fitness Certificate (Form 32)",
            "Safety Induction & EHS Card"
        ]

        for c in contractors:
            for doc in doc_types:
                iss = today - timedelta(days=random.randint(60, 300))
                # Distribute some valid, some expiring soon, some expired
                roll = random.random()
                if roll < 0.70:
                    exp = today + timedelta(days=random.randint(45, 240))
                    v_status = "Verified"
                elif roll < 0.88:
                    exp = today + timedelta(days=random.randint(5, 25))
                    v_status = "Expiring Soon"
                else:
                    exp = today - timedelta(days=random.randint(5, 45))
                    v_status = "Expired"

                comp = ComplianceRecord(
                    contractor_id=c.id,
                    employee_id=None,
                    document_type=doc,
                    document_number=f"DOC-MSIL-{random.randint(100000, 999999)}",
                    issue_date=iss,
                    expiry_date=exp,
                    verification_status=v_status,
                    remarks=f"Statutory audit certificate verified for {c.agency_name}.",
                    document_url=f"/documents/compliance/{c.id}_{doc.replace(' ', '_').lower()}.pdf"
                )
                db.session.add(comp)

        print("[SEED INFO] Seeding Operational Anomaly Logs...")
        anomalies_data = [
            {
                "incident_id": "ANOM-2026-0819-01",
                "entity_type": "Gate Pass",
                "entity_id": "GP-2026-0803",
                "anomaly_type": "Unusual Gate-Pass Duration & Overstay",
                "severity": "Critical",
                "anomaly_score": -0.682,
                "description": "Contractor technician overstayed in Paint Shop Bake Zone by 14.5 hours beyond valid Gate Pass expiration time.",
                "status": "Active"
            },
            {
                "incident_id": "ANOM-2026-0819-02",
                "entity_type": "Shift Overtime",
                "entity_id": "MSIL-CNT-1014",
                "anomaly_type": "Excessive Continuous Overtime Breach",
                "severity": "High",
                "anomaly_score": -0.541,
                "description": "Worker logged 3 consecutive shifts (25.5 total hours) on Stamping Press Line without mandatory 16-hour safety recovery interval.",
                "status": "Active"
            },
            {
                "incident_id": "ANOM-2026-0819-03",
                "entity_type": "Attendance",
                "entity_id": "DEPT-WELD-01",
                "anomaly_type": "Sudden Absenteeism Surge Spike",
                "severity": "High",
                "anomaly_score": -0.495,
                "description": "Welding Shop Shift B recorded 24.8% absenteeism (+3.8 standard deviations above 30-day baseline), triggering a 14-worker deficit.",
                "status": "Under Investigation"
            },
            {
                "incident_id": "ANOM-2026-0819-04",
                "entity_type": "Contractor",
                "entity_id": "VEND-APX-06",
                "anomaly_type": "Statutory Compliance Expiration Breach",
                "severity": "Critical",
                "anomaly_score": -0.710,
                "description": "Workmen Compensation Insurance Policy expired 18 days ago. 12 active contractual workers flagged for plant entry suspension.",
                "status": "Active"
            },
            {
                "incident_id": "ANOM-2026-0819-05",
                "entity_type": "Gate Pass",
                "entity_id": "GP-2026-0811",
                "anomaly_type": "Irregular Entry Point Violation",
                "severity": "Medium",
                "anomaly_score": -0.380,
                "description": "Gate pass issued for Gate 4 Logistics utilized at Gate 1 Main Security without escort authorization.",
                "status": "Resolved"
            }
        ]

        for anom in anomalies_data:
            anomaly = AnomalyLog(
                incident_id=anom["incident_id"],
                entity_type=anom["entity_type"],
                entity_id=anom["entity_id"],
                anomaly_type=anom["anomaly_type"],
                severity=anom["severity"],
                anomaly_score=anom["anomaly_score"],
                description=anom["description"],
                status=anom["status"],
                detected_at=datetime.utcnow() - timedelta(hours=random.randint(2, 48))
            )
            db.session.add(anomaly)

        db.session.commit()
        print("[SEED SUCCESS] Complete MSIL FRMS Database successfully populated with 65 employees, 6 contractors, 25 gate passes, attendance logs, compliance records, and anomaly logs!")

if __name__ == '__main__':
    seed_database()
