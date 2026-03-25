from flask import Blueprint, render_template, request, flash, redirect, url_for, g
from services.supabase_client import supabase
from utils.decorators import login_required, admin_required

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory')

@inventory_bp.route('/')
@login_required
def dashboard():
    # Dashboard analytics and overview
    products_count = supabase.table('products').select('*', count='exact').execute().count
    sales_total_resp = supabase.table('sales').select('total_amount').execute()
    total_revenue = sum(item['total_amount'] for item in sales_total_resp.data) if sales_total_resp.data else 0

    low_stock_resp = supabase.table('inventory').select('quantity, low_stock_threshold, products(name)').execute()
    low_stock_items = [
        {'name': item['products']['name'], 'quantity': item['quantity']}
        for item in low_stock_resp.data if item['quantity'] <= item['low_stock_threshold']
    ] if low_stock_resp.data else []

    return render_template('inventory/dashboard.html', 
                           products_count=products_count or 0, 
                           total_revenue=total_revenue, 
                           low_stock_items=low_stock_items,
                           user=g.user)

@inventory_bp.route('/products')
@login_required
def list_products():
    res = supabase.table('products').select('*, inventory(quantity)').execute()
    products = res.data if res.data else []
    
    # Process products to extract inventory quantity
    processed_products = []
    for p in products:
        qty = 0
        if 'inventory' in p and p['inventory']:
            qty = p['inventory'][0].get('quantity', 0) if isinstance(p['inventory'], list) else p['inventory'].get('quantity', 0)
        p['quantity'] = qty
        processed_products.append(p)

    return render_template('inventory/products.html', products=processed_products, user=g.user)

@inventory_bp.route('/products/add', methods=['POST'])
@login_required
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        sku = request.form.get('sku')
        category = request.form.get('category')
        price = request.form.get('price')
        description = request.form.get('description', '')
        quantity = int(request.form.get('quantity', 0))
        
        # Add Product
        try:
            prod_res = supabase.table('products').insert({
                'name': name,
                'sku': sku,
                'category': category,
                'price': float(price),
                'description': description
            }).execute()
            
            product_id = prod_res.data[0]['id']
            # Initialize Inventory
            supabase.table('inventory').insert({
                'product_id': product_id,
                'quantity': quantity,
                'low_stock_threshold': 10
            }).execute()
            flash("Product added successfully.", "success")
        except Exception as e:
            flash(f"Error adding product: {str(e)}", "danger")

    return redirect(url_for('inventory.list_products'))

@inventory_bp.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    try:
        supabase.table('products').delete().eq('id', product_id).execute()
        flash("Product deleted successfully.", "success")
    except Exception as e:
        flash(f"Error deleting product: {str(e)}", "danger")
    return redirect(url_for('inventory.list_products'))
