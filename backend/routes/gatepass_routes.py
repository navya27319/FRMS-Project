from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from backend.models.entities import db, GatePass, GatePassApproval, Contractor

gatepass_bp = Blueprint('gatepasses', __name__, url_prefix='/api/gate-passes')

STAGE_CONFIG = [
    {'stage_number': 1, 'stage_name': 'Department Coordinator', 'role': 'dept_coordinator'},
    {'stage_number': 2, 'stage_name': 'Department Head', 'role': 'dept_head'},
    {'stage_number': 3, 'stage_name': 'SCA / Compliance', 'role': 'safety_officer'},
    {'stage_number': 4, 'stage_name': 'Vigilance', 'role': 'safety_officer'},
    {'stage_number': 5, 'stage_name': 'Safety & EHS', 'role': 'safety_officer'}
]

@gatepass_bp.route('', methods=['GET'])
def get_gate_passes():
    query = GatePass.query

    status = request.args.get('status', '').strip()
    stage = request.args.get('stage', '').strip()
    department = request.args.get('department', '').strip()
    search = request.args.get('search', '').strip()

    if status and status != 'All':
        query = query.filter(GatePass.status == status)

    if stage and stage != 'All':
        try:
            query = query.filter(GatePass.current_stage == int(stage))
        except ValueError:
            pass

    if department and department != 'All':
        query = query.filter(GatePass.department == department)

    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (GatePass.id.ilike(search_fmt)) |
            (GatePass.worker_name.ilike(search_fmt)) |
            (GatePass.purpose.ilike(search_fmt))
        )

    passes = query.order_by(GatePass.request_date.desc(), GatePass.id.desc()).all()
    return jsonify({
        'count': len(passes),
        'gate_passes': [p.to_dict() for p in passes]
    }), 200

@gatepass_bp.route('/<gp_id>', methods=['GET'])
def get_gate_pass(gp_id):
    gp = GatePass.query.get(gp_id)
    if not gp:
        return jsonify({'error': 'Gate Pass not found'}), 404
    return jsonify({'gate_pass': gp.to_dict()}), 200

@gatepass_bp.route('', methods=['POST'])
def create_gate_pass():
    data = request.get_json() or {}
    
    # Auto-generate ID if missing
    today_str = datetime.utcnow().strftime('%Y%m%d')
    count = GatePass.query.filter(GatePass.id.like(f"GP-{today_str[:6]}%")).count() + 1
    new_id = data.get('id') or f"GP-{today_str[:6]}-{count:02d}"

    worker_name = data.get('worker_name', '').strip()
    department = data.get('department', '').strip()
    purpose = data.get('purpose', '').strip()

    if not worker_name or not department or not purpose:
        return jsonify({'error': 'Worker Name, Department, and Purpose are required'}), 400

    req_date = datetime.utcnow().date()
    val_from_str = data.get('validity_from')
    val_to_str = data.get('validity_to')

    if val_from_str:
        val_from = datetime.fromisoformat(val_from_str.replace('Z', ''))
    else:
        val_from = datetime.utcnow()

    if val_to_str:
        val_to = datetime.fromisoformat(val_to_str.replace('Z', ''))
    else:
        val_to = val_from + timedelta(hours=24)

    gp = GatePass(
        id=new_id,
        worker_name=worker_name,
        worker_type=data.get('worker_type', 'Contractual'),
        employee_id=data.get('employee_id') or None,
        contractor_id=data.get('contractor_id') or None,
        department=department,
        purpose=purpose,
        request_date=req_date,
        validity_from=val_from,
        validity_to=val_to,
        status='Pending',
        current_stage=1,
        plant_gate=data.get('plant_gate', 'Gate No. 3 (North Logistics)'),
        escort_name=data.get('escort_name', 'Line Supervisor'),
        created_by=data.get('created_by', 'Department Coordinator'),
        remarks=data.get('remarks', 'Initial request submitted for approval.')
    )
    db.session.add(gp)

    # Initialize all 5 stage approvals
    for stage_info in STAGE_CONFIG:
        approval = GatePassApproval(
            gate_pass_id=new_id,
            stage_number=stage_info['stage_number'],
            stage_name=stage_info['stage_name'],
            status='Pending'
        )
        db.session.add(approval)

    db.session.commit()
    return jsonify({
        'message': f'Gate Pass {new_id} initiated at Stage 1 (Department Coordinator)',
        'gate_pass': gp.to_dict()
    }), 201

@gatepass_bp.route('/<gp_id>/action', methods=['PUT'])
def process_stage_action(gp_id):
    """
    Approve or Reject the current stage of a gate pass.
    Body:
    {
        "action": "approve" | "reject",
        "approver_name": "Dr. Arvind Swaminathan",
        "approver_role": "Department Head",
        "comments": "Approved for emergency line maintenance"
    }
    """
    gp = GatePass.query.get(gp_id)
    if not gp:
        return jsonify({'error': 'Gate Pass not found'}), 404

    data = request.get_json() or {}
    action = data.get('action', 'approve').lower()
    approver_name = data.get('approver_name', 'Authorized Approver')
    approver_role = data.get('approver_role', 'Reviewer')
    comments = data.get('comments', '')

    current_stage_num = gp.current_stage

    # Find the current stage approval record
    current_approval = GatePassApproval.query.filter_by(
        gate_pass_id=gp.id,
        stage_number=current_stage_num
    ).first()

    if not current_approval:
        return jsonify({'error': f'Stage {current_stage_num} record not found'}), 500

    if action == 'approve':
        current_approval.status = 'Approved'
        current_approval.approver_name = approver_name
        current_approval.approver_role = approver_role
        current_approval.comments = comments or f'Approved stage {current_stage_num}'
        current_approval.action_date = datetime.utcnow()

        if current_stage_num < 5:
            # Advance to next stage
            gp.current_stage = current_stage_num + 1
            gp.status = 'In Review'
            msg = f'Stage {current_stage_num} approved. Pass forwarded to Stage {gp.current_stage} ({STAGE_CONFIG[gp.current_stage-1]["stage_name"]}).'
        else:
            # Completed all 5 stages
            gp.status = 'Approved'
            msg = f'Final Stage 5 Safety clearance completed. Gate Pass {gp.id} is now APPROVED for plant entry!'
    
    elif action == 'reject':
        current_approval.status = 'Rejected'
        current_approval.approver_name = approver_name
        current_approval.approver_role = approver_role
        current_approval.comments = comments or f'Rejected at stage {current_stage_num}'
        current_approval.action_date = datetime.utcnow()

        gp.status = 'Rejected'
        msg = f'Gate Pass {gp.id} was rejected at Stage {current_stage_num} by {approver_name}.'

    else:
        return jsonify({'error': 'Invalid action. Must be "approve" or "reject"'}), 400

    db.session.commit()
    return jsonify({
        'message': msg,
        'gate_pass': gp.to_dict()
    }), 200

@gatepass_bp.route('/stats', methods=['GET'])
def get_gate_pass_stats():
    total = GatePass.query.count()
    approved = GatePass.query.filter_by(status='Approved').count()
    pending = GatePass.query.filter_by(status='Pending').count()
    in_review = GatePass.query.filter_by(status='In Review').count()
    rejected = GatePass.query.filter_by(status='Rejected').count()

    # Stage distribution of active/pending passes
    stages = {}
    for s in range(1, 6):
        count = GatePass.query.filter(GatePass.current_stage == s, GatePass.status.in_(['Pending', 'In Review'])).count()
        stages[f'Stage {s}'] = {
            'stage_number': s,
            'stage_name': STAGE_CONFIG[s-1]['stage_name'],
            'pending_count': count
        }

    return jsonify({
        'total_passes': total,
        'approved_count': approved,
        'pending_count': pending,
        'in_review_count': in_review,
        'rejected_count': rejected,
        'stage_pipeline': list(stages.values())
    }), 200
