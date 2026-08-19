from datetime import datetime
from flask import Blueprint, request, jsonify
from backend.models.entities import db, Employee, FlexiAllocation

flexi_bp = Blueprint('flexi', __name__, url_prefix='/api/flexi-resources')

@flexi_bp.route('', methods=['GET'])
def get_flexi_resources():
    query = Employee.query.filter(Employee.employment_type.in_(['Flexi', 'Contractual']))

    department = request.args.get('department', '').strip()
    availability = request.args.get('availability', '').strip()
    shift = request.args.get('shift', '').strip()
    search = request.args.get('search', '').strip()

    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (Employee.full_name.ilike(search_fmt)) |
            (Employee.id.ilike(search_fmt)) |
            (Employee.department.ilike(search_fmt))
        )

    if department and department != 'All':
        query = query.filter(Employee.department == department)

    if availability and availability != 'All':
        query = query.filter(Employee.availability_status == availability)

    if shift and shift != 'All':
        query = query.filter(Employee.shift == shift)

    workers = query.all()
    
    # Enrich with current active allocation if any
    result = []
    for w in workers:
        w_dict = w.to_dict()
        active_alloc = FlexiAllocation.query.filter_by(employee_id=w.id, status='Active').first()
        w_dict['active_allocation'] = active_alloc.to_dict() if active_alloc else None
        result.append(w_dict)

    return jsonify({
        'count': len(result),
        'flexi_resources': result
    }), 200

@flexi_bp.route('/allocate', methods=['POST'])
def allocate_flexi_resource():
    data = request.get_json() or {}
    employee_id = data.get('employee_id')
    to_department = data.get('to_department')
    shift = data.get('shift', 'Shift A')
    assigned_by = data.get('assigned_by', 'Plant Supervisor')
    reason = data.get('reason', 'Production Workload Spike Reallocation')

    if not employee_id or not to_department:
        return jsonify({'error': 'Employee ID and Target Department are required'}), 400

    emp = Employee.query.get(employee_id)
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404

    # Close any existing active allocation
    active_alloc = FlexiAllocation.query.filter_by(employee_id=emp.id, status='Active').first()
    if active_alloc:
        active_alloc.status = 'Completed'
        active_alloc.release_date = datetime.utcnow().date()

    # Create new allocation
    new_alloc = FlexiAllocation(
        employee_id=emp.id,
        from_department=emp.department,
        to_department=to_department,
        shift=shift,
        assigned_date=datetime.utcnow().date(),
        assigned_by=assigned_by,
        reason=reason,
        status='Active'
    )
    db.session.add(new_alloc)

    # Update employee availability & shift
    emp.availability_status = 'Allocated'
    emp.shift = shift
    db.session.commit()

    return jsonify({
        'message': f'Flexi worker {emp.full_name} successfully allocated to {to_department} ({shift})',
        'allocation': new_alloc.to_dict(),
        'employee': emp.to_dict()
    }), 200

@flexi_bp.route('/deallocate', methods=['POST'])
def deallocate_flexi_resource():
    data = request.get_json() or {}
    employee_id = data.get('employee_id')

    if not employee_id:
        return jsonify({'error': 'Employee ID is required'}), 400

    emp = Employee.query.get(employee_id)
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404

    active_alloc = FlexiAllocation.query.filter_by(employee_id=emp.id, status='Active').first()
    if active_alloc:
        active_alloc.status = 'Completed'
        active_alloc.release_date = datetime.utcnow().date()

    emp.availability_status = 'Available'
    db.session.commit()

    return jsonify({
        'message': f'Worker {emp.full_name} released back to general available flexi pool',
        'employee': emp.to_dict()
    }), 200

@flexi_bp.route('/stats', methods=['GET'])
def get_flexi_stats():
    total_flexi = Employee.query.filter_by(employment_type='Flexi').count()
    available = Employee.query.filter_by(employment_type='Flexi', availability_status='Available').count()
    allocated = Employee.query.filter_by(employment_type='Flexi', availability_status='Allocated').count()
    in_shift = Employee.query.filter_by(employment_type='Flexi', availability_status='In Shift').count()
    on_leave = Employee.query.filter_by(employment_type='Flexi', availability_status='On Leave').count()

    utilization = round((allocated + in_shift) / total_flexi * 100, 1) if total_flexi > 0 else 0.0

    return jsonify({
        'total_flexi_pool': total_flexi,
        'available_count': available,
        'allocated_count': allocated,
        'in_shift_count': in_shift,
        'on_leave_count': on_leave,
        'utilization_rate_pct': utilization
    }), 200
