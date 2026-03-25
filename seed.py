import os
import bcrypt
from datetime import datetime
from dotenv import load_dotenv
from services.supabase_client import supabase

load_dotenv()

def seed_database():
    print("Beginning Database Seeding Process...")

    try:
        # Check if users already exist
        users_check = supabase.table('users').select('id').limit(1).execute()
        if users_check.data:
            print("Database already contains data. Aborting seed to prevent duplicates.")
            return

        # 1. Create Roles (assuming roles might be manually created or we insert them)
        roles_data = [{"id": 1, "name": "Admin"}, {"id": 2, "name": "Staff"}]
        try:
            supabase.table('roles').insert(roles_data).execute()
            print("Inserted Roles.")
        except Exception as e:
            print(f"Roles might already exist: {str(e)}")

        # 2. Add sample Users
        admin_pw = bcrypt.hashpw('Admin@123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        staff_pw = bcrypt.hashpw('Staff@123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        users_res = supabase.table('users').insert([
            {'username': 'AdminUser', 'email': 'admin@demo.com', 'password_hash': admin_pw, 'role_id': 1},
            {'username': 'StaffMember', 'email': 'staff@demo.com', 'password_hash': staff_pw, 'role_id': 2}
        ]).execute()
        print("Inserted Users.")

        # 3. Add sample Products
        products_data = [
            {'name': 'Wireless Ergonomic Mouse', 'sku': 'EL-M-001', 'category': 'Electronics', 'price': 49.99, 'description': 'Comfortable wireless mouse with 2.4G connector.'},
            {'name': 'Mechanical Gaming Keyboard', 'sku': 'EL-K-002', 'category': 'Electronics', 'price': 129.50, 'description': 'RGB mechanical keyboard with red switches.'},
            {'name': 'Noise Cancelling Headphones', 'sku': 'AU-H-003', 'category': 'Audio', 'price': 199.99, 'description': 'Over-ear active noise cancellation.'},
            {'name': '27-inch 4K Monitor', 'sku': 'EL-MN-004', 'category': 'Electronics', 'price': 349.00, 'description': 'IPS display with 144Hz refresh rate.'},
            {'name': 'Ergonomic Office Chair', 'sku': 'FU-C-005', 'category': 'Furniture', 'price': 249.00, 'description': 'Lumbar support and adjustable height.'}
        ]
        prod_res = supabase.table('products').insert(products_data).execute()
        print("Inserted Products.")
        
        # 4. Insert Inventory
        inventory_data = []
        for i, p in enumerate(prod_res.data):
            # Make one low-stock
            qty = 5 if i == 0 else (25 * (i+1))
            inventory_data.append({
                'product_id': p['id'],
                'quantity': qty,
                'low_stock_threshold': 10
            })
        supabase.table('inventory').insert(inventory_data).execute()
        print("Inserted Inventory Data.")
        
        # 5. Insert Suppliers
        suppliers_data = [
            {'name': 'TechTronix Wholesale', 'contact_email': 'sales@techtronix.com', 'phone': '555-0199', 'address': 'Silicon Valley, CA'},
            {'name': 'Global Furnishings', 'contact_email': 'support@gf.com', 'phone': '555-0122', 'address': 'New York, NY'}
        ]
        suppliers_res = supabase.table('suppliers').insert(suppliers_data).execute()
        print("Inserted Suppliers.")

        # 6. Insert Purchase Orders
        po_data = [
            {'supplier_id': suppliers_res.data[0]['id'], 'total_amount': 2500.00, 'status': 'Pending'},
            {'supplier_id': suppliers_res.data[1]['id'], 'total_amount': 1200.50, 'status': 'Completed'}
        ]
        supabase.table('purchases').insert(po_data).execute()
        print("Inserted Purchase Orders.")
        
        # 7. Insert Sample Sales
        sales_data = [
            {'user_id': users_res.data[1]['id'], 'total_amount': 249.98},
            {'user_id': users_res.data[1]['id'], 'total_amount': 349.00}
        ]
        supabase.table('sales').insert(sales_data).execute()
        print("Inserted Sales Data.")

        print("\nSeed completed successfully!")
        print("Admin Login:")
        print("Email: admin@demo.com")
        print("Password: Admin@123\n")

    except Exception as e:
        print(f"Error seeding database: {str(e)}")

if __name__ == '__main__':
    seed_database()
