from datetime import datetime
from flask import Blueprint, request, jsonify
from backend.models.entities import db, Contractor, ComplianceRecord, Employee

contractor_bp = Blueprint('contractors', __name__, url_prefix='/api/contractors')

@contractor_bp.route('', methods=['GET'])
def get_contractors():
    contractors = Contractor.query.all()
    result = []
    for c in contractors:
        c_dict = c.to_dict()
        # Recount active workers
        c_dict['active_workers'] = Employee.query.filter_by(contractor_id=c.id).count()
        # Count compliance documents and expired count
        comp_records = ComplianceRecord.query.filter_by(contractor_id=c.id).all()
        c_dict['total_documents'] = len(comp_records)
        c_dict['expired_documents'] = sum(1 for cr in comp_records if cr.verification_status == 'Expired')
        c_dict['expiring_soon_documents'] = sum(1 for cr in comp_records if cr.verification_status == 'Expiring Soon')
        result.append(c_dict)

    return jsonify({
        'count': len(result),
        'contractors': result
    }), 200

@contractor_bp.route('/<contractor_id>', methods=['GET'])
def get_contractor(contractor_id):
    c = Contractor.query.get(contractor_id)
    if not c:
        return jsonify({'error': 'Contractor not found'}), 404

    c_dict = c.to_dict()
    c_dict['workers'] = [e.to_dict() for e in c.employees]
    c_dict['compliance_records'] = [cr.to_dict() for cr in c.compliance_records]
    return jsonify({'contractor': c_dict}), 200

@contractor_bp.route('', methods=['POST'])
def create_contractor():
    data = request.get_json() or {}
    
    # Auto-generate ID if missing
    agency_name = data.get('agency_name', '').strip()
    contact_person = data.get('contact_person', '').strip()
    phone = data.get('phone', '').strip()
    email = data.get('email', '').strip()

    if not agency_name or not contact_person or not phone:
        return jsonify({'error': 'Agency Name, Contact Person, and Phone are required'}), 400

    c_id = data.get('id') or f"VEND-{agency_name[:3].upper()}-{Contractor.query.count()+1:02d}"

    contractor = Contractor(
        id=c_id,
        agency_name=agency_name,
        contact_person=contact_person,
        phone=phone,
        email=email or f"info@{agency_name.lower().replace(' ', '')}.in",
        compliance_score=float(data.get('compliance_score', 95.0)),
        rating=float(data.get('rating', 4.5)),
        status=data.get('status', 'Active'),
        address=data.get('address', 'Industrial Area, Gurugram / Manesar')
    )
    db.session.add(contractor)
    db.session.commit()

    return jsonify({
        'message': 'Contractor agency registered successfully',
        'contractor': contractor.to_dict()
    }), 201

@contractor_bp.route('/<contractor_id>', methods=['PUT'])
def update_contractor(contractor_id):
    c = Contractor.query.get(contractor_id)
    if not c:
        return jsonify({'error': 'Contractor not found'}), 404

    data = request.get_json() or {}
    c.agency_name = data.get('agency_name', c.agency_name)
    c.contact_person = data.get('contact_person', c.contact_person)
    c.phone = data.get('phone', c.phone)
    c.email = data.get('email', c.email)
    c.compliance_score = float(data.get('compliance_score', c.compliance_score))
    c.rating = float(data.get('rating', c.rating))
    c.status = data.get('status', c.status)
    c.address = data.get('address', c.address)

    db.session.commit()
    return jsonify({
        'message': 'Contractor updated successfully',
        'contractor': c.to_dict()
    }), 200
