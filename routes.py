from __future__ import annotations
import secrets
from datetime import datetime
from pathlib import Path
from flask import Blueprint, current_app, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

from app import db
from models import DiveSite, DiveProfile

bp = Blueprint("main", __name__)



@bp.get("/api/sites")
def api_sites_list():
    sites = DiveSite.query.order_by(DiveSite.name.asc()).all()
    return jsonify([s.to_dict() for s in sites])

@bp.post("/api/sites")
def api_sites_create():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    try:
        lat = float(data.get("lat")); lon = float(data.get("lon"))
    except (TypeError, ValueError):
        return jsonify({"error": "lat/lon must be numbers"}), 400
    if not name:
        return jsonify({"error": "Name is required"}), 400
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify({"error": "Invalid coordinates"}), 400
    site = DiveSite(name=name, lat=lat, lon=lon)
    db.session.add(site); db.session.commit()
    return jsonify(site.to_dict()), 201

@bp.post("/upload")
def upload_profile():
    file = request.files.get("file")
    if not file or file.filename == "":
        return _error(400, "No file provided")
    allowed = set(current_app.config.get("ALLOWED_EXT", []))
    ext = (file.filename.rsplit(".", 1)[-1]).lower() if "." in file.filename else ""
    if ext not in allowed:
        return _error(400, f"Invalid file type .{ext}. Allowed: {', '.join(sorted(allowed))}")
    site_id = request.form.get("site_id")
    if site_id:
        site = db.session.get(DiveSite, int(site_id))
        if not site:
            return _error(404, "Selected site not found")
    else:
        name = (request.form.get("new_site_name") or "").strip()
        try:
            lat = float(request.form.get("new_site_lat")); lon = float(request.form.get("new_site_lon"))
        except (TypeError, ValueError):
            return _error(400, "Invalid lat/lon for new site")
        if not name:
            return _error(400, "New site name is required")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return _error(400, "Invalid coordinates for new site")
        site = DiveSite(name=name, lat=lat, lon=lon)
        db.session.add(site); db.session.flush()
    upload_dir = Path(current_app.config["UPLOAD_DIR"])
    safe_name = secure_filename(file.filename)
    token = secrets.token_hex(4)
    final_name = f"{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{token}_{safe_name}"
    file.save(upload_dir / final_name)
    profile = DiveProfile(site_id=site.id, filename=final_name)
    db.session.add(profile); db.session.commit()
    return jsonify({"ok": True, "profile_id": profile.id, "site": site.to_dict(), "filename": final_name}), 201

@bp.get("/uploads/<path:fname>")
def download(fname: str):
    upload_dir = Path(current_app.config["UPLOAD_DIR"]).resolve()
    return send_from_directory(upload_dir, fname, as_attachment=True)

def _error(code: int, message: str):
    resp = jsonify({"error": message, "code": code})
    return resp, code

@bp.get("/_test_map")
def test_map():
    return """
<!doctype html>
<html><head>
<meta charset="utf-8">
<title>Leaflet Test</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>#map{height:520px}</style>
</head><body>
<div id="map"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
console.log('init map test');
const map = L.map('map').setView([60.17, 24.94], 6);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19, attribution: '&copy; OpenStreetMap'
}).addTo(map);
</script>
</body></html>
"""
