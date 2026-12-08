# C:\Users\Windows11\AppData\Local\Programs\Python\Python313\python.exe project\app.py
from flask import Flask, request, jsonify, render_template
from .db_connect import get_connection
import os

# templates/static are located one level above this `project/` folder in the workspace
app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), '..', 'static')
)

# ============================
# DATABASE CONNECTION
# ============================
def get_db():
    return get_connection()

# ============================
# PAGES (HTML routes)
# ============================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/milk-collection')
def milk():
    return render_template('milk.html')

@app.route('/products')
def products():
    return render_template('products.html')

@app.route('/billing')
def billing():
    return render_template('billing.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')


# ============================
# 1. ADD MILK COLLECTION
# ============================
@app.route('/add_milk', methods=['POST'])
def add_milk():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT 1 FROM Supplier WHERE supplier_id = %s", (data['supplier_id'],))
        if cursor.fetchone() is None:
            return jsonify({"status": "error", "message": "Supplier ID not found"}), 400

        cursor.execute("""
            INSERT INTO MilkCollection (supplier_id, quantity, date, time, batch_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['supplier_id'], data['quantity'], data['date'], data['time'], data['batch_id']))
        conn.commit()
        return jsonify({"status": "success", "message": "Milk collection added successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 2. ADD PRODUCT BATCH
# ============================
@app.route('/add_product_batch', methods=['POST'])
def add_product_batch():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    try:
        if data.get('price') is not None:
            cursor.execute("UPDATE Product SET price = %s WHERE product_id = %s", (float(data['price']), data['product_id']))

        cursor.execute("""
            INSERT INTO ProductBatch (product_id, batch_id, manufacture_date, expiry_date, quantity)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['product_id'], data['batch_id'], data['mfg'], data['exp'], data['qty']))
        conn.commit()
        return jsonify({"status": "success", "message": "Product batch added successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/add_product', methods=['POST'])
def add_product():
    data = request.json
    name = (data.get('product_name') or '').strip()
    price = data.get('price')
    if not name or price is None:
        return jsonify({"status": "error", "message": "Product name and price are required"}), 400
    try:
        price = float(price)
    except Exception:
        return jsonify({"status": "error", "message": "Price must be a number"}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Product (product_name, price) VALUES (%s, %s)", (name, price))
        conn.commit()
        return jsonify({"status": "success", "product_id": cursor.lastrowid})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/delete_product', methods=['POST'])
def delete_product():
    data = request.json
    product_id = data.get('product_id')
    if not product_id:
        return jsonify({"status": "error", "message": "Product ID is required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM BillDetails WHERE product_id=%s", (product_id,))
        if cursor.fetchone()[0] > 0:
            return jsonify({"status": "error", "message": "Cannot delete product because it is used in existing bills."}), 409
        cursor.execute("SELECT COUNT(*) FROM ProductBatch WHERE product_id=%s", (product_id,))
        if cursor.fetchone()[0] > 0:
            return jsonify({"status": "error", "message": "Cannot delete product because it has existing batches."}), 409

        cursor.execute("DELETE FROM Product WHERE product_id=%s", (product_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({"status": "error", "message": "Product not found"}), 404
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/delete_product_batch', methods=['POST'])
def delete_product_batch():
    data = request.json
    batch_id = data.get('product_batch_id')
    if not batch_id:
        return jsonify({"status": "error", "message": "Product batch ID is required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        # Check if this product batch is used in Sales table
        cursor.execute("SELECT COUNT(*) FROM Sales WHERE product_batch_id=%s", (batch_id,))
        if cursor.fetchone()[0] > 0:
            return jsonify({"status": "error", "message": "Cannot delete batch because it is used in existing sales records."}), 409

        # Delete the product batch
        cursor.execute("DELETE FROM ProductBatch WHERE product_batch_id=%s", (batch_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return jsonify({"status": "error", "message": "Product batch not found"}), 404
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 3. GENERATE BILL
# ============================
@app.route('/generate_bill', methods=['POST'])
def generate_bill():
    data = request.json
    items = data['items']
    conn = get_db()
    cursor = conn.cursor()
    try:
        total_amount = 0
        cursor.execute("INSERT INTO Bill (date, total_amount) VALUES (CURDATE(), 0)")
        bill_id = cursor.lastrowid

        for item in items:
            product_id = item['product_id']
            qty = item['quantity']
            cursor.execute("SELECT price FROM Product WHERE product_id = %s", (product_id,))
            result = cursor.fetchone()
            if not result:
                return jsonify({"error": f"Product {product_id} not found"}), 400
            price = result[0]
            total = price * qty
            total_amount += total
            cursor.execute("""
                INSERT INTO BillDetails (bill_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
            """, (bill_id, product_id, qty, total))

        cursor.execute("UPDATE Bill SET total_amount = %s WHERE bill_id = %s", (total_amount, bill_id))
        conn.commit()
        return jsonify({"status": "success", "bill_id": bill_id, "total_amount": total_amount})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 4. SALES REPORT
# ============================
@app.route('/sales_report', methods=['GET'])
def sales_report():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT SUM(total_amount) FROM Bill")
        total = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT p.product_name, SUM(bd.quantity) AS total_sold
            FROM BillDetails bd
            JOIN Product p ON bd.product_id = p.product_id
            GROUP BY p.product_name
            ORDER BY total_sold DESC
        """)
        products = cursor.fetchall()
        return jsonify({
            "status": "success",
            "total_revenue": float(total),
            "most_sold_products": products
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 5. GET ALL SUPPLIERS
# ============================
@app.route('/get_suppliers')
def get_suppliers():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT supplier_id, name, phone FROM Supplier ORDER BY supplier_id")
        rows = cursor.fetchall()
        return jsonify({"suppliers": rows})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/get_supplier/<int:supplier_id>')
def get_supplier(supplier_id):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT supplier_id, name, phone FROM Supplier WHERE supplier_id = %s", (supplier_id,))
        row = cursor.fetchone()
        if row is None:
            return jsonify({"status": "error", "message": "Supplier not found"}), 404
        return jsonify({"status": "success", "supplier": {"supplier_id": row[0], "name": row[1], "phone": row[2]}})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# Frontend page to view/add suppliers
@app.route('/suppliers')
def suppliers_page():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT supplier_id, name, phone FROM Supplier ORDER BY supplier_id")
        rows = cursor.fetchall()
        return render_template('suppliers.html', suppliers=rows)
    except Exception as e:
        return str(e), 500
    finally:
        cursor.close(); conn.close()


@app.route('/add_supplier', methods=['POST'])
def add_supplier():
    data = request.get_json() or request.form
    name = (data.get('name') or '').strip()
    phone = (data.get('phone') or '').strip() or None
    if not name:
        return jsonify({"status":"error","message":"name is required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT supplier_id FROM Supplier WHERE name = %s AND phone <=> %s", (name, phone))
        existing = cursor.fetchone()
        if existing:
            return jsonify({"status":"success","supplier_id": existing[0], "message": "Supplier already exists"})

        cursor.execute("INSERT INTO Supplier (name, phone) VALUES (%s, %s)", (name, phone))
        conn.commit()
        new_id = cursor.lastrowid
        return jsonify({"status":"success","supplier_id": new_id})
    except Exception as e:
        return jsonify({"status":"error","message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 6. GET ALL PRODUCTS
# ============================
@app.route('/get_products')
def get_products():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT product_id, product_name, price FROM Product ORDER BY product_name, price")
        rows = cursor.fetchall()
        return jsonify({"products": rows})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


@app.route('/get_batches')
def get_batches():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT batch_id, collection_date, total_quantity FROM Batch ORDER BY batch_id")
        rows = cursor.fetchall()
        result = [(r[0], str(r[1]) if r[1] else '', r[2]) for r in rows]
        return jsonify({"batches": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 7. GET PRODUCT BATCHES
# ============================
@app.route('/get_product_batches')
def get_product_batches():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT pb.product_batch_id, pb.batch_id, p.product_name,
                   pb.manufacture_date, pb.expiry_date, pb.quantity
            FROM ProductBatch pb
            JOIN Product p ON pb.product_id = p.product_id
            ORDER BY pb.product_batch_id DESC
        """)
        rows = cursor.fetchall()
        # Convert dates to string
        result = [(r[0], r[1], r[2], str(r[3]), str(r[4]), r[5]) for r in rows]
        return jsonify({"batches": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 8. GET BILLS
# ============================
@app.route('/get_bills')
def get_bills():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT bill_id, date, total_amount FROM Bill ORDER BY bill_id DESC")
        rows = cursor.fetchall()
        result = [(r[0], str(r[1]), r[2]) for r in rows]
        return jsonify({"bills": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 9. GET ALL SALES
# ============================
@app.route('/get_all_sales')
def get_all_sales():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT bd.bill_detail_id, p.product_name, bd.quantity, bd.price, b.date
            FROM BillDetails bd
            JOIN Bill b ON bd.bill_id = b.bill_id
            JOIN Product p ON bd.product_id = p.product_id
            ORDER BY bd.bill_detail_id DESC
        """)
        rows = cursor.fetchall()
        result = [(r[0], r[1], r[2], r[3], str(r[4])) for r in rows]
        return jsonify({"sales": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 10. DASHBOARD STATS SUMMARY
# ============================
@app.route('/stats_summary')
def stats_summary():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT SUM(quantity) FROM MilkCollection")
        total_milk = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM Product")
        total_products = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Bill")
        total_bills = cursor.fetchone()[0]

        return jsonify({
            "total_milk":     float(total_milk),
            "total_products": total_products,
            "total_bills":    total_bills
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 12. MILK COLLECTION SUMMARY
# ============================
@app.route('/milk_summary')
def milk_summary():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT IFNULL(SUM(quantity), 0) FROM MilkCollection WHERE date = CURDATE()")
        today_total = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM Supplier")
        total_suppliers = cursor.fetchone()[0]

        return jsonify({
            "today_total": float(today_total),
            "total_suppliers": total_suppliers
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# 11. RECENT SALES (dashboard)
# ============================
@app.route('/recent_sales')
def recent_sales():
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT b.bill_id, IFNULL(SUM(bd.quantity), 0) AS total_quantity,
                   b.total_amount, b.date
            FROM Bill b
            LEFT JOIN BillDetails bd ON b.bill_id = bd.bill_id
            GROUP BY b.bill_id
            ORDER BY b.bill_id DESC LIMIT 5
        """)
        rows = cursor.fetchall()
        result = [{"bill_id": r[0], "quantity": r[1], "total_price": r[2], "date": str(r[3])} for r in rows]
        return jsonify({"sales": result})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cursor.close(); conn.close()


# ============================
# RUN SERVER
# ============================
if __name__ == '__main__':
    app.run(debug=True)
