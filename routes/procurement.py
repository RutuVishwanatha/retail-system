from flask import Blueprint, render_template, request, flash, redirect, url_for, g
from services.supabase_client import supabase
from utils.decorators import login_required, admin_required

procurement_bp = Blueprint('procurement', __name__, url_prefix='/procurement')

@procurement_bp.route('/')
@login_required
def dashboard():
    suppliers_res = supabase.table('suppliers').select('*').execute().data
    purchases_res = supabase.table('purchases').select('*, suppliers(name)').execute().data
    return render_template('procurement/dashboard.html', 
                           suppliers=suppliers_res or [], 
                           purchases=purchases_res or [], 
                           user=g.user)

@procurement_bp.route('/suppliers/add', methods=['POST'])
@login_required
@admin_required
def add_supplier():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    address = request.form.get('address')
    
    try:
        supabase.table('suppliers').insert({
            'name': name,
            'contact_email': email,
            'phone': phone,
            'address': address
        }).execute()
        flash("Supplier added successfully.", "success")
    except Exception as e:
        flash(f"Error adding supplier: {str(e)}", "danger")

    return redirect(url_for('procurement.dashboard'))

@procurement_bp.route('/suppliers/delete/<int:supplier_id>', methods=['POST'])
@login_required
@admin_required
def delete_supplier(supplier_id):
    try:
        supabase.table('suppliers').delete().eq('id', supplier_id).execute()
        flash("Vendor deleted successfully.", "success")
    except Exception as e:
        flash(f"Error deleting vendor: {str(e)}", "danger")
    return redirect(url_for('procurement.dashboard'))

@procurement_bp.route('/purchase/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_purchase():
    if request.method == 'POST':
        supplier_id = request.form.get('supplier_id')
        total_amount = float(request.form.get('total_amount', 0))
        
        try:
            res = supabase.table('purchases').insert({
                'supplier_id': supplier_id,
                'total_amount': total_amount,
                'status': 'Pending'
            }).execute()
            flash("Purchase Order created.", "success")
        except Exception as e:
            flash(f"Error creating PO: {str(e)}", "danger")
        return redirect(url_for('procurement.dashboard'))

    suppliers = supabase.table('suppliers').select('*').execute().data
    return render_template('procurement/add_purchase.html', suppliers=suppliers, user=g.user)

@procurement_bp.route('/purchase/receive/<int:purchase_id>', methods=['POST'])
@login_required
@admin_required
def receive_purchase(purchase_id):
    # For a real system we'd parse line items. For demo, we just update status.
    # In a full flow, this would read purchase_items and increment inventory.
    try:
        supabase.table('purchases').update({'status': 'Completed'}).eq('id', purchase_id).execute()
        flash(f"Purchase {purchase_id} marked as Received.", "success")
    except Exception as e:
        flash(f"Error receiving PO: {str(e)}", "danger")
    return redirect(url_for('procurement.dashboard'))
