from datetime import datetime
from flask import Blueprint, request, jsonify
from backend.models.entities import db, Employee, EmployeeSkill, Contractor

employee_bp = Blueprint('employees', __name__, url_prefix='/api/employees')

@employee_bp.route('', methods=['GET'])
def get_employees():
    query = Employee.query

    # Filters
    search = request.args.get('search', '').strip()
    department = request.args.get('department', '').strip()
    employment_type = request.args.get('employment_type', '').strip()
    availability = request.args.get('availability', '').strip()
    shift = request.args.get('shift', '').strip()
    skill = request.args.get('skill', '').strip()
    sort_by = request.args.get('sort_by', 'id')
    sort_order = request.args.get('sort_order', 'asc')

    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (Employee.full_name.ilike(search_fmt)) |
            (Employee.id.ilike(search_fmt)) |
            (Employee.designation.ilike(search_fmt)) |
            (Employee.email.ilike(search_fmt))
        )

    if department and department != 'All':
        query = query.filter(Employee.department == department)

    if employment_type and employment_type != 'All':
        query = query.filter(Employee.employment_type == employment_type)

    if availability and availability != 'All':
        query = query.filter(Employee.availability_status == availability)

    if shift and shift != 'All':
        query = query.filter(Employee.shift == shift)

    if skill:
        query = query.join(EmployeeSkill).filter(EmployeeSkill.skill_name.ilike(f"%{skill}%"))

    # Sorting
    sort_col = getattr(Employee, sort_by, Employee.id)
    if sort_order == 'desc':
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    employees = query.all()
    return jsonify({
        'count': len(employees),
        'employees': [e.to_dict() for e in employees]
    }), 200

@employee_bp.route('/<emp_id>', methods=['GET'])
def get_employee(emp_id):
    emp = Employee.query.get(emp_id)
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404
    
    emp_data = emp.to_dict()
    emp_data['allocations'] = [a.to_dict() for a in emp.allocations]
    emp_data['recent_attendance'] = [att.to_dict() for att in emp.attendance_records[-10:]]
    emp_data['compliance_records'] = [c.to_dict() for c in emp.compliance_records]
    return jsonify({'employee': emp_data}), 200

@employee_bp.route('', methods=['POST'])
def create_employee():
    data = request.get_json() or {}
    
    # Generate ID if missing
    emp_type = data.get('employment_type', 'Flexi')
    prefix = 'MSIL-FLX' if emp_type == 'Flexi' else ('MSIL-CNT' if emp_type == 'Contractual' else 'MSIL-EMP')
    last_emp = Employee.query.filter(Employee.id.like(f"{prefix}-%")).order_by(Employee.id.desc()).first()
    
    if last_emp:
        try:
            num = int(last_emp.id.split('-')[-1]) + 1
            new_id = f"{prefix}-{num}"
        except Exception:
            new_id = f"{prefix}-{datetime.utcnow().strftime('%M%S')}"
    else:
        new_id = f"{prefix}-1001"

    emp_id = data.get('id') or new_id

    # Validation
    if not data.get('full_name') or not data.get('department') or not data.get('designation'):
        return jsonify({'error': 'Name, Department, and Designation are required fields'}), 400

    employee = Employee(
        id=emp_id,
        full_name=data.get('full_name').strip(),
        email=data.get('email', '').strip(),
        phone=data.get('phone', '').strip(),
        department=data.get('department').strip(),
        designation=data.get('designation').strip(),
        employment_type=emp_type,
        experience_years=float(data.get('experience_years', 1.0)),
        availability_status=data.get('availability_status', 'Available'),
        shift=data.get('shift', 'Shift A'),
        plant_location=data.get('plant_location', 'Manesar Plant'),
        hourly_rate=float(data.get('hourly_rate', 180.0)),
        contractor_id=data.get('contractor_id') or None
    )
    db.session.add(employee)

    # Add skills
    skills = data.get('skills', [])
    for idx, s in enumerate(skills):
        skill_name = s.get('skill_name') if isinstance(s, dict) else s
        prof = s.get('proficiency_level', 'Intermediate') if isinstance(s, dict) else 'Intermediate'
        if skill_name:
            sk = EmployeeSkill(
                employee_id=emp_id,
                skill_name=skill_name.strip(),
                proficiency_level=prof,
                years_experience=float(data.get('experience_years', 1.0)),
                is_primary=(idx == 0)
            )
            db.session.add(sk)

    db.session.commit()
    return jsonify({
        'message': 'Employee registered successfully',
        'employee': employee.to_dict()
    }), 201

@employee_bp.route('/<emp_id>', methods=['PUT'])
def update_employee(emp_id):
    emp = Employee.query.get(emp_id)
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404

    data = request.get_json() or {}
    emp.full_name = data.get('full_name', emp.full_name).strip()
    emp.email = data.get('email', emp.email)
    emp.phone = data.get('phone', emp.phone)
    emp.department = data.get('department', emp.department)
    emp.designation = data.get('designation', emp.designation)
    emp.employment_type = data.get('employment_type', emp.employment_type)
    emp.experience_years = float(data.get('experience_years', emp.experience_years))
    emp.availability_status = data.get('availability_status', emp.availability_status)
    emp.shift = data.get('shift', emp.shift)
    emp.plant_location = data.get('plant_location', emp.plant_location)
    emp.hourly_rate = float(data.get('hourly_rate', emp.hourly_rate))
    emp.contractor_id = data.get('contractor_id', emp.contractor_id) or None

    # Update skills if provided
    if 'skills' in data:
        EmployeeSkill.query.filter_by(employee_id=emp_id).delete()
        for idx, s in enumerate(data['skills']):
            skill_name = s.get('skill_name') if isinstance(s, dict) else s
            prof = s.get('proficiency_level', 'Intermediate') if isinstance(s, dict) else 'Intermediate'
            if skill_name:
                sk = EmployeeSkill(
                    employee_id=emp_id,
                    skill_name=skill_name.strip(),
                    proficiency_level=prof,
                    years_experience=emp.experience_years,
                    is_primary=(idx == 0)
                )
                db.session.add(sk)

    db.session.commit()
    return jsonify({
        'message': 'Employee updated successfully',
        'employee': emp.to_dict()
    }), 200

@employee_bp.route('/<emp_id>', methods=['DELETE'])
def delete_employee(emp_id):
    emp = Employee.query.get(emp_id)
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404

    db.session.delete(emp)
    db.session.commit()
    return jsonify({'message': f'Employee {emp_id} deleted successfully'}), 200
