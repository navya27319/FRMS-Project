from datetime import datetime, date
from flask import Blueprint, request, jsonify
from backend.models.entities import db, Attendance, Employee

attendance_bp = Blueprint('attendance', __name__, url_prefix='/api/attendance')

@attendance_bp.route('', methods=['GET'])
def get_attendance():
    query = Attendance.query

    date_str = request.args.get('date', '').strip()
    department = request.args.get('department', '').strip()
    shift = request.args.get('shift', '').strip()
    status = request.args.get('status', '').strip()
    employee_id = request.args.get('employee_id', '').strip()

    if date_str:
        try:
            filter_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            query = query.filter(Attendance.date == filter_date)
        except ValueError:
            pass

    if department and department != 'All':
        query = query.filter(Attendance.department == department)

    if shift and shift != 'All':
        query = query.filter(Attendance.shift == shift)

    if status and status != 'All':
        query = query.filter(Attendance.status == status)

    if employee_id:
        query = query.filter(Attendance.employee_id == employee_id)

    records = query.order_by(Attendance.date.desc(), Attendance.id.desc()).limit(150).all()
    return jsonify({
        'count': len(records),
        'attendance': [r.to_dict() for r in records]
    }), 200

@attendance_bp.route('/mark', methods=['POST'])
def mark_attendance():
    data = request.get_json() or {}
    employee_id = data.get('employee_id')
    att_date_str = data.get('date') or datetime.utcnow().strftime('%Y-%m-%d')
    att_date = datetime.strptime(att_date_str, '%Y-%m-%d').date()
    shift = data.get('shift', 'Shift A')
    status = data.get('status', 'Present')
    check_in = data.get('check_in_time')
    check_out = data.get('check_out_time')
    hours = float(data.get('hours_worked', 8.0))
    ot = float(data.get('overtime_hours', 0.0))

    if not employee_id:
        return jsonify({'error': 'Employee ID is required'}), 400

    emp = Employee.query.get(employee_id)
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404

    # Check if attendance already exists for date
    record = Attendance.query.filter_by(employee_id=employee_id, date=att_date).first()
    if record:
        record.shift = shift
        record.status = status
        record.check_in_time = check_in or record.check_in_time
        record.check_out_time = check_out or record.check_out_time
        record.hours_worked = hours
        record.overtime_hours = ot
        record.department = emp.department
    else:
        record = Attendance(
            employee_id=employee_id,
            date=att_date,
            shift=shift,
            check_in_time=check_in or "06:00",
            check_out_time=check_out or "14:30",
            status=status,
            hours_worked=hours,
            overtime_hours=ot,
            department=emp.department
        )
        db.session.add(record)

    db.session.commit()
    return jsonify({
        'message': f'Attendance marked for {emp.full_name}',
        'record': record.to_dict()
    }), 200

@attendance_bp.route('/summary', methods=['GET'])
def get_attendance_summary():
    date_str = request.args.get('date', datetime.utcnow().strftime('%Y-%m-%d'))
    try:
        query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        query_date = datetime.utcnow().date()

    # Get records for the given date (or latest date with records)
    records = Attendance.query.filter_by(date=query_date).all()
    if not records:
        latest = Attendance.query.order_by(Attendance.date.desc()).first()
        if latest:
            query_date = latest.date
            records = Attendance.query.filter_by(date=query_date).all()

    total = len(records)
    present = sum(1 for r in records if r.status in ['Present', 'Overtime'])
    absent = sum(1 for r in records if r.status == 'Absent')
    late = sum(1 for r in records if r.status == 'Late')
    on_leave = sum(1 for r in records if r.status == 'On Leave')
    overtime_count = sum(1 for r in records if r.overtime_hours > 0)
    total_ot_hours = sum(r.overtime_hours for r in records)

    attendance_rate = round((present + late) / total * 100, 1) if total > 0 else 92.5
    absenteeism_rate = round(absent / total * 100, 1) if total > 0 else 7.5

    # Department breakdown
    dept_stats = {}
    for r in records:
        d = r.department or 'Other'
        if d not in dept_stats:
            dept_stats[d] = {'department': d, 'total': 0, 'present': 0, 'absent': 0, 'late': 0}
        dept_stats[d]['total'] += 1
        if r.status in ['Present', 'Overtime']:
            dept_stats[d]['present'] += 1
        elif r.status == 'Absent':
            dept_stats[d]['absent'] += 1
        elif r.status == 'Late':
            dept_stats[d]['late'] += 1

    return jsonify({
        'date': query_date.isoformat(),
        'total_logged': total,
        'present_count': present,
        'absent_count': absent,
        'late_count': late,
        'on_leave_count': on_leave,
        'overtime_workers': overtime_count,
        'total_overtime_hours': round(total_ot_hours, 1),
        'attendance_rate_pct': attendance_rate,
        'absenteeism_rate_pct': absenteeism_rate,
        'department_breakdown': list(dept_stats.values())
    }), 200
