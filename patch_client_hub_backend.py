from pathlib import Path

p = Path("app.py")
src = p.read_text(encoding="utf-8")

anchor = '@app.get("/api/pending")'
if src.count(anchor) != 1:
    raise SystemExit("STOP: API insertion point not unique. No changes made.")

patch = r'''
@app.post("/api/client-hub")
@auth
def client_hub_add():
    d = request.get_json(silent=True) or {}

    name = str(d.get("name", "")).strip()
    phone = "".join(ch for ch in str(d.get("phone", "")) if ch.isdigit())[-10:]
    language = str(d.get("language", "mr")).strip().lower()
    product_type = str(d.get("product_type", "")).strip()
    product_name = str(d.get("product_name", "")).strip()
    renewal_date = str(d.get("renewal_date", "")).strip()

    if not name:
        return jsonify(error="Client name is required"), 400
    if len(phone) != 10:
        return jsonify(error="Enter a valid 10-digit mobile number"), 400
    if language not in ("en", "mr", "hi", "kn", "ur", "gu", "ta", "te", "bn", "pa"):
        return jsonify(error="Invalid language"), 400
    if not product_type:
        return jsonify(error="Product type is required"), 400

    try:
        amount = int(float(d.get("amount", 0)))
        last_contacted = int(d.get("last_contacted_days_ago", 30))
        datetime.date.fromisoformat(renewal_date)
    except (ValueError, TypeError):
        return jsonify(error="Enter valid amount, contact days and renewal date"), 400

    if amount < 0 or last_contacted < 0:
        return jsonify(error="Amount and contact days cannot be negative"), 400

    consent_value = d.get("consent", False)
    if consent_value not in (True, False, 0, 1):
        return jsonify(error="Consent must be explicitly Yes or No"), 400
    consent = int(consent_value)

    c = get_conn()
    try:
        duplicate = c.execute(
            "SELECT id FROM clients WHERE user_id=? AND phone=? LIMIT 1",
            (U(), phone)
        ).fetchone()
        if duplicate:
            return jsonify(error="A client with this mobile number already exists",
                           duplicate_id=duplicate["id"]), 409

        cur = c.execute(
            """INSERT INTO clients
               (user_id,name,language,phone,product_type,product_name,amount,
                renewal_date,last_contacted_days_ago,consent)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (U(), name, language, phone, product_type, product_name,
             amount, renewal_date, last_contacted, consent)
        )
        c.commit()
        return jsonify(ok=True, client_id=cur.lastrowid), 201
    finally:
        c.close()


@app.get("/api/client-hub/search")
@auth
def client_hub_search():
    q = str(request.args.get("q", "")).strip()
    if not q:
        return jsonify([])

    c = get_conn()
    try:
        if q.isdigit():
            found = c.execute(
                """SELECT id,name,phone,language,product_type,product_name,
                          amount,renewal_date,consent
                   FROM clients WHERE user_id=? AND
                   (id=? OR phone LIKE ?) ORDER BY name LIMIT 50""",
                (U(), int(q), "%" + q + "%")
            ).fetchall()
        else:
            found = c.execute(
                """SELECT id,name,phone,language,product_type,product_name,
                          amount,renewal_date,consent
                   FROM clients WHERE user_id=? AND name LIKE ?
                   ORDER BY name LIMIT 50""",
                (U(), "%" + q + "%")
            ).fetchall()
        return jsonify([dict(r) for r in found])
    finally:
        c.close()


@app.get("/api/client-hub/<int:client_id>")
@auth
def client_hub_detail(client_id):
    result = rows(
        """SELECT *, CAST(julianday(renewal_date)-
           julianday('now','localtime') AS INTEGER) AS days_left
           FROM clients WHERE id=? AND user_id=?""",
        (client_id, U())
    )
    if not result:
        return jsonify(error="Client not found"), 404
    return jsonify(result[0])


@app.put("/api/client-hub/<int:client_id>")
@auth
def client_hub_edit(client_id):
    d = request.get_json(silent=True) or {}

    name = str(d.get("name", "")).strip()
    phone = "".join(ch for ch in str(d.get("phone", "")) if ch.isdigit())[-10:]
    language = str(d.get("language", "mr")).strip().lower()
    product_type = str(d.get("product_type", "")).strip()
    product_name = str(d.get("product_name", "")).strip()
    renewal_date = str(d.get("renewal_date", "")).strip()

    if not name:
        return jsonify(error="Client name is required"), 400
    if len(phone) != 10:
        return jsonify(error="Enter a valid 10-digit mobile number"), 400
    if language not in ("en", "mr", "hi", "kn", "ur", "gu", "ta", "te", "bn", "pa"):
        return jsonify(error="Invalid language"), 400
    if not product_type:
        return jsonify(error="Product type is required"), 400

    try:
        amount = int(float(d.get("amount", 0)))
        last_contacted = int(d.get("last_contacted_days_ago", 30))
        datetime.date.fromisoformat(renewal_date)
    except (ValueError, TypeError):
        return jsonify(error="Enter valid amount, contact days and renewal date"), 400

    if amount < 0 or last_contacted < 0:
        return jsonify(error="Amount and contact days cannot be negative"), 400

    consent_value = d.get("consent", False)
    if consent_value not in (True, False, 0, 1):
        return jsonify(error="Consent must be explicitly Yes or No"), 400
    consent = int(consent_value)

    c = get_conn()
    try:
        existing = c.execute(
            "SELECT id FROM clients WHERE id=? AND user_id=?",
            (client_id, U())
        ).fetchone()
        if not existing:
            return jsonify(error="Client not found"), 404

        duplicate = c.execute(
            """SELECT id FROM clients
               WHERE user_id=? AND phone=? AND id<>? LIMIT 1""",
            (U(), phone, client_id)
        ).fetchone()
        if duplicate:
            return jsonify(error="Another client already uses this mobile number",
                           duplicate_id=duplicate["id"]), 409

        c.execute(
            """UPDATE clients SET name=?,language=?,phone=?,product_type=?,
               product_name=?,amount=?,renewal_date=?,
               last_contacted_days_ago=?,consent=?
               WHERE id=? AND user_id=?""",
            (name, language, phone, product_type, product_name, amount,
             renewal_date, last_contacted, consent, client_id, U())
        )
        c.commit()
        return jsonify(ok=True, client_id=client_id)
    finally:
        c.close()


'''

p.write_text(src.replace(anchor, patch + anchor), encoding="utf-8")
print("SUCCESS: Client Hub backend APIs added.")