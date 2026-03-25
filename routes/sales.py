from flask import Blueprint, render_template, request, flash, redirect, url_for, g, jsonify
from services.supabase_client import supabase
from utils.decorators import login_required, admin_required

sales_bp = Blueprint('sales', __name__, url_prefix='/sales')

@sales_bp.route('/')
@login_required
def dashboard():
    res = supabase.table('sales').select('*, users(username)').execute()
    sales_list = res.data if res.data else []
    return render_template('sales/dashboard.html', sales=sales_list, user=g.user)

@sales_bp.route('/pos')
@login_required
def pos():
    # Simple POS interface - fetches all available products with stock
    res = supabase.table('products').select('*, inventory(quantity)').execute()
    products = []
    if res.data:
        for p in res.data:
            qty = p['inventory'][0].get('quantity', 0) if isinstance(p['inventory'], list) and p['inventory'] else 0
            if qty > 0:
                p['quantity'] = qty
                products.append(p)

    return render_template('sales/pos.html', products=products, user=g.user)

@sales_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    # Assume cart data is sent as JSON
    cart = request.json.get('cart', [])
    if not cart:
        return jsonify({"success": False, "message": "Cart is empty"}), 400

    try:
        total_amount = sum(item['price'] * item['quantity'] for item in cart)
        
        # 1. Create Sale Record
        sale_res = supabase.table('sales').insert({
            'user_id': g.user['id'],
            'total_amount': total_amount
        }).execute()
        
        sale_id = sale_res.data[0]['id']

        # 2. Add Sale Items & Update Inventory
        for item in cart:
            supabase.table('sale_items').insert({
                'sale_id': sale_id,
                'product_id': item['id'],
                'quantity': item['quantity'],
                'unit_price': item['price']
            }).execute()

            # Decrement inventory stock
            supabase.rpc('decrement_inventory', {'p_id': item['id'], 'qty': item['quantity']}).execute()
            # Wait, Supabase RPC might require a custom stored procedure. 
            # Alternatively, fetch current quantity and update (Risk of race conditions if high concurrency, but acceptable for this demo).
            # We'll use a direct update for simplicity if RPC isn't available. Let's do a fetch + update.
            current_inv = supabase.table('inventory').select('quantity').eq('product_id', item['id']).execute().data[0]
            new_qty = current_inv['quantity'] - item['quantity']
            supabase.table('inventory').update({'quantity': new_qty}).eq('product_id', item['id']).execute()

        return jsonify({"success": True, "message": "Checkout completed successfully!", "sale_id": sale_id})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
