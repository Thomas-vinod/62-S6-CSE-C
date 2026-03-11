from flask import Flask, render_template, request, jsonify
import db_manager

app = Flask(__name__)

# --- Routes ---

@app.route('/')
def index():
    """Main page - Customer Zone."""
    return render_template('index.html')

@app.route('/admin')
def admin_page():
    """Admin Panel page."""
    return render_template('admin.html')

# --- API Endpoints ---

@app.route('/api/items', methods=['GET'])
def get_items():
    """API for fetching items."""
    only_available = request.args.get('available', 'false').lower() == 'true'
    items = db_manager.get_all_items(only_available=only_available)
    # Convert list of tuples to list of dicts for JSON
    item_list = [
        {"item_id": i[0], "name": i[1], "category": i[2], "price": i[3], "quantity": i[4]}
        for i in items
    ]
    return jsonify(item_list)

@app.route('/api/purchase', methods=['POST'])
def purchase():
    """API for processing a purchase."""
    data = request.json
    cart = data.get('cart', [])
    payment_method = data.get('payment_method', 'Cash')
    
    if not cart:
        return jsonify({"success": False, "message": "Cart is empty"}), 400

    try:
        total = 0
        for item in cart:
            item_id = item['item_id']
            qty = item['qty']
            db_item = db_manager.get_item_by_id(item_id)
            
            if not db_item:
                return jsonify({"success": False, "message": f"Item {item_id} not found"}), 404
            if db_item[3] < qty:
                return jsonify({"success": False, "message": f"Insufficient stock for {db_item[0]}"}), 400
            
            total += db_item[2] * qty
            db_manager.update_quantity(item_id, -qty)
            
        return jsonify({"success": True, "total": total, "payment_method": payment_method, "message": f"Purchase successful via {payment_method}!"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """API for admin authentication."""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if db_manager.authenticate_admin(username, password):
        db_manager.log_admin_login(username)
        return jsonify({"success": True, "message": "Login successful"})
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/api/admin/add_item', methods=['POST'])
def add_new_item():
    """API for adding a new item."""
    data = request.json
    name = data.get('name')
    category = data.get('category')
    price = data.get('price')
    quantity = data.get('quantity')
    
    try:
        item_id = db_manager.add_item(name, category, price, quantity)
        return jsonify({"success": True, "item_id": item_id, "message": f"Item '{name}' added"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/update_stock', methods=['POST'])
def update_item_stock():
    """API for updating item stock quantity."""
    data = request.json
    item_id = data.get('item_id')
    delta = data.get('delta')
    
    if item_id is None or delta is None:
        return jsonify({"success": False, "message": "Missing item_id or delta"}), 400
        
    try:
        db_manager.update_quantity(item_id, delta)
        return jsonify({"success": True, "message": "Stock updated successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/update_item', methods=['POST'])
def update_item():
    """API for updating full item details."""
    data = request.json
    item_id = data.get('item_id')
    name = data.get('name')
    category = data.get('category')
    price = data.get('price')
    quantity = data.get('quantity')
    
    if item_id is None:
        return jsonify({"success": False, "message": "Missing item_id"}), 400
        
    try:
        db_manager.update_item_details(item_id, name, category, price, quantity)
        return jsonify({"success": True, "message": f"Item {item_id} updated successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/delete_item', methods=['POST'])
def delete_item():
    """API for deleting an item."""
    data = request.json
    item_id = data.get('item_id')
    
    if item_id is None:
        return jsonify({"success": False, "message": "Missing item_id"}), 400
        
    try:
        db_manager.remove_item(item_id)
        return jsonify({"success": True, "message": f"Item {item_id} deleted successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/login_logs', methods=['GET'])
def get_login_logs():
    """API for fetching admin login logs."""
    logs = db_manager.get_admin_login_logs()
    log_list = [
        {"username": l[0], "date": l[1], "time": l[2]}
        for l in logs
    ]
    return jsonify(log_list)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
