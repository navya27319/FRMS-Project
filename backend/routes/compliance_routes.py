from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from backend.models.entities import db, ComplianceRecord, Contractor, Employee

compliance_bp = Blueprint('compliance', __name__, url_prefix='/api/compliance')

@compliance_bp.route('', methods=['GET'])
def get_compliance_records():
    query = ComplianceRecord.query

    status = request.args.get('status', '').strip()
    contractor_id = request.args.get('contractor_id', '').strip()
    document_type = request.args.get('document_type', '').strip()

    if status and status != 'All':
        query = query.filter(ComplianceRecord.verification_status == status)

    if contractor_id and contractor_id != 'All':
        query = query.filter(ComplianceRecord.contractor_id == contractor_id)

    if document_type and document_type != 'All':
        query = query.filter(ComplianceRecord.document_type == document_type)

    records = query.order_by(ComplianceRecord.expiry_date.asc()).all()
    return jsonify({
        'count': len(records),
        'compliance_records': [r.to_dict() for r in records]
    }), 200

@compliance_bp.route('', methods=['POST'])
def create_compliance_record():
    data = request.get_json() or {}
    
    contractor_id = data.get('contractor_id')
    doc_type = data.get('document_type')
    doc_num = data.get('document_number') or f"DOC-MSIL-{datetime.utcnow().strftime('%H%M%S')}"
    iss_date_str = data.get('issue_date') or datetime.utcnow().strftime('%Y-%m-%d')
    exp_date_str = data.get('expiry_date')

    if not doc_type or not exp_date_str:
        return jsonify({'error': 'Document Type and Expiry Date are required'}), 400

    iss_date = datetime.strptime(iss_date_str, '%Y-%m-%d').date()
    exp_date = datetime.strptime(exp_date_str, '%Y-%m-%d').date()

    # Determine status based on expiration date
    today = datetime.utcnow().date()
    if exp_date < today:
        status = 'Expired'
    elif exp_date <= today + timedelta(days=30):
        status = 'Expiring Soon'
    else:
        status = 'Verified'

    record = ComplianceRecord(
        contractor_id=contractor_id or None,
        employee_id=data.get('employee_id') or None,
        document_type=doc_type,
        document_number=doc_num,
        issue_date=iss_date,
        expiry_date=exp_date,
        verification_status=status,
        remarks=data.get('remarks', 'Statutory document uploaded and recorded.'),
        document_url=data.get('document_url')
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({
        'message': 'Compliance record added successfully',
        'compliance_record': record.to_dict()
    }), 201

@compliance_bp.route('/<int:record_id>', methods=['PUT'])
def update_compliance_record(record_id):
    rec = ComplianceRecord.query.get(record_id)
    if not rec:
        return jsonify({'error': 'Record not found'}), 404

    data = request.get_json() or {}
    rec.verification_status = data.get('verification_status', rec.verification_status)
    rec.remarks = data.get('remarks', rec.remarks)
    
    if data.get('expiry_date'):
        rec.expiry_date = datetime.strptime(data['expiry_date'], '%Y-%m-%d').date()

    db.session.commit()
    return jsonify({
        'message': 'Compliance record updated successfully',
        'compliance_record': rec.to_dict()
    }), 200

@compliance_bp.route('/summary', methods=['GET'])
def get_compliance_summary():
    total = ComplianceRecord.query.count()
    verified = ComplianceRecord.query.filter_by(verification_status='Verified').count()
    expiring_soon = ComplianceRecord.query.filter_by(verification_status='Expiring Soon').count()
    expired = ComplianceRecord.query.filter_by(verification_status='Expired').count()
    action_req = ComplianceRecord.query.filter_by(verification_status='Action Required').count()

    overall_score = round((verified / total * 100), 1) if total > 0 else 95.0

    return jsonify({
        'total_documents': total,
        'verified_count': verified,
        'expiring_soon_count': expiring_soon,
        'expired_count': expired,
        'action_required_count': action_req,
        'compliance_health_score': overall_score
    }), 200
