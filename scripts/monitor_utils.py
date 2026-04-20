import os
import sys
import argparse
import hashlib
import time
import json
from datetime import datetime

# PLANTILLA MAESTRA DEL HTML (Generada limpia cada vez)
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Pipeline [[PIPELINE_ID]]</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        :root { --primary: #2563eb; --bg: #f8fafc; --text: #1e293b; --border: #e2e8f0; }
        body { font-family: 'Inter', sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 20px; }
        .header { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
        h1 { margin: 0; font-size: 1.5rem; color: #0f172a; }
        .meta { color: #64748b; font-size: 0.9rem; margin-top: 5px; }
        .badge { background: #eff6ff; color: var(--primary); padding: 4px 8px; border-radius: 6px; font-weight: 600; font-size: 0.8rem; margin-right: 5px; }
        .actions { display: flex; gap: 10px; }
        .btn { text-decoration: none; padding: 8px 16px; border-radius: 8px; font-weight: 600; transition: 0.2s; border: none; cursor: pointer; font-size: 0.9rem; font-family: 'Inter', sans-serif; }
        .btn-back { background: #cbd5e1; color: #334155; }
        .btn-back:hover { background: #94a3b8; color: white; }
        .btn-refresh { background: #10b981; color: white; display: flex; align-items: center; gap: 5px; }
        .btn-refresh:hover { background: #059669; }
        .filters { background: white; padding: 15px; border-radius: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px; border: 1px solid var(--border); }
        .filter-group { flex: 1; min-width: 150px; }
        .filter-group label { display: block; font-size: 0.75rem; font-weight: 700; color: #64748b; margin-bottom: 4px; text-transform: uppercase; }
        .filter-input { width: 100%; padding: 8px 12px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 0.9rem; outline: none; box-sizing: border-box; }
        .table-container { background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }
        table { width: 100%; border-collapse: collapse; }
        th { background: #f1f5f9; text-align: left; padding: 12px 16px; font-size: 0.8rem; text-transform: uppercase; color: #475569; font-weight: 700; border-bottom: 2px solid var(--border); }
        td { padding: 12px 16px; border-bottom: 1px solid var(--border); font-size: 0.9rem; }
        .capsule-row { cursor: pointer; transition: background 0.2s; }
        .capsule-row:hover { background: #f1f5f9; }
        .capsule-row td { font-weight: 600; color: #0f172a; }
        .arrow { display: inline-block; transition: transform 0.3s; margin-right: 8px; font-size: 0.8rem; color: #64748b; }
        .expanded .arrow { transform: rotate(90deg); }
        .detail-row { display: none; background: #f8fafc; }
        .detail-row.show { display: table-row; }
        .detail-container { padding: 10px 20px 20px 40px; box-shadow: inset 0 4px 6px -4px rgba(0,0,0,0.1); }
        .nested-table { width: 100%; background: white; border-radius: 8px; border: 1px solid #e2e8f0; font-size: 0.85rem; }
        .nested-table th { background: #e2e8f0; color: #64748b; font-size: 0.7rem; padding: 8px; }
        .nested-table td { padding: 8px; font-weight: 400; }
        .status-badge { display: inline-flex; align-items: center; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; }
        .st-success { background: #dcfce7; color: #166534; }
        .st-failed { background: #fee2e2; color: #991b1b; }
        .st-running { background: #fef9c3; color: #854d0e; }
        .log-link { color: var(--primary); text-decoration: none; font-weight: 600; font-size: 0.85rem; }
    </style>
</head>
<body>
    <div class="header">
        <div class="title">
            <h1>🚀 Monitor #[[PIPELINE_ID]]</h1>
            <div class="meta">
                <span class="badge">[[ARCHITECTURE]]</span>
                <span class="badge">[[SCOPE]]</span>
                <span class="badge">📅 [[START_TIME]]</span>
            </div>
        </div>
        <div class="actions">
            <button onclick="window.location.reload()" class="btn btn-refresh">🔄 Actualizar</button>
            <a href="index.html" class="btn btn-back">⬅️ Historial</a>
        </div>
    </div>
    <div class="filters">
        <div class="filter-group"><label>Buscar Cápsula</label><input type="text" id="fCapsule" class="filter-input" placeholder="Nombre de cápsula..." onkeyup="applyFilters()"></div>
        <div class="filter-group"><label>Estado Global</label>
            <select id="fStatus" class="filter-input" onchange="applyFilters()">
                <option value="">Todos</option>
                <option value="SUCCESS">✅ Success</option>
                <option value="FAILED">❌ Failed</option>
                <option value="RUNNING">⏳ Running</option>
            </select>
        </div>
    </div>
    <div class="table-container">
        <table id="mainTable">
            <thead>
                <tr>
                    <th style="width: 40%">Cápsula</th>
                    <th style="width: 20%">Última Acción</th>
                    <th style="width: 20%">Estado Global</th>
                    <th style="width: 20%">Última Act.</th>
                </tr>
            </thead>
            <tbody id="tableBody">
[[TABLE_ROWS]]
            </tbody>
        </table>
    </div>
    <script>
        function toggleDetails(capsuleId) {
            const row = document.getElementById('cap_' + capsuleId);
            const detail = document.getElementById('det_' + capsuleId);
            const arrow = document.getElementById('arr_' + capsuleId);
            if (!detail) return;
            if (detail.classList.contains('show')) {
                detail.classList.remove('show');
                row.classList.remove('expanded');
                arrow.style.transform = 'rotate(0deg)';
            } else {
                detail.classList.add('show');
                row.classList.add('expanded');
                arrow.style.transform = 'rotate(90deg)';
            }
        }
        window.onload = function() { applyFilters(); };
        function applyFilters() {
            const vCap = document.getElementById('fCapsule').value.toUpperCase();
            const vStatus = document.getElementById('fStatus').value.toUpperCase();
            const tableBody = document.getElementById("tableBody");
            const parentRows = tableBody.getElementsByClassName("capsule-row");
            for (let i = 0; i < parentRows.length; i++) {
                const row = parentRows[i];
                const detailRow = row.nextElementSibling;
                const tCap = row.cells[0].textContent || "";
                const tStatus = row.cells[2].textContent || "";
                if (tCap.toUpperCase().includes(vCap) && (vStatus === "" || tStatus.toUpperCase().includes(vStatus))) {
                    row.style.display = "";
                } else { 
                    row.style.display = "none"; 
                    if(detailRow && detailRow.classList.contains('detail-row')) { detailRow.style.display = "none"; }
                }
            }
        }
    </script>
</body>
</html>"""

def get_status_html(status):
    s = status.lower()
    if s == "success": return "✅ SUCCESS", "st-success"
    if s == "failed": return "❌ FAILED", "st-failed"
    return "⏳ RUNNING", "st-running"

def update_live_dashboard(data):
    html_path = os.environ.get("LIVE_DASHBOARD_PATH")
    if not html_path: return
    
    # Trabajaremos con el JSON asociado
    json_path = html_path.replace(".html", ".json")
    if not os.path.exists(json_path):
        print(f"⚠️ [DASHBOARD] ERROR: No existe base de datos JSON {json_path}")
        return

    # Bloqueo atómico
    lock_path = json_path + ".lock"
    lock_acquired = False
    
    if os.path.exists(lock_path):
        try:
            if time.time() - os.path.getmtime(lock_path) > 30:
                os.rmdir(lock_path)
        except: pass
        
    for _ in range(150): 
        try:
            os.mkdir(lock_path)
            lock_acquired = True
            break
        except FileExistsError:
            time.sleep(0.1)
            
    if not lock_acquired:
        print("⚠️ [DASHBOARD] Timeout de concurrencia al leer JSON.")
        return

    try:
        # 1. LEER DATOS ACTUALES
        with open(json_path, "r", encoding="utf-8") as f:
            db = json.load(f)

        raw_capsule = str(data.get('capsule', 'unknown'))
        safe_job_name = str(data.get('job_name', 'unknown'))
        current_time = datetime.now().strftime('%H:%M:%S')

        # 2. ACTUALIZAR DICCIONARIO PYTHON (Súper seguro, no hay HTML aquí)
        if raw_capsule not in db["capsules"]:
            db["capsules"][raw_capsule] = {"last_job": "", "status": "RUNNING", "time": "", "jobs": {}}

        db["capsules"][raw_capsule]["jobs"][safe_job_name] = {
            "stage": data["stage"],
            "status": data["status"],
            "time": current_time,
            "url": data["job_url"]
        }
        
        db["capsules"][raw_capsule]["last_job"] = safe_job_name
        db["capsules"][raw_capsule]["time"] = current_time

        # Analizamos todos los jobs de esta cápsula en tiempo real
        all_jobs = db["capsules"][raw_capsule]["jobs"].values()
        
        has_failed = any(j["status"].lower() == "failed" for j in all_jobs)
        has_running = any(j["status"].lower() == "running" for j in all_jobs)
        has_deploy_success = any(j["stage"].lower() == "deploy" and j["status"].lower() == "success" for j in all_jobs)

        if has_failed:
            db["capsules"][raw_capsule]["status"] = "FAILED"
        elif has_running:
            db["capsules"][raw_capsule]["status"] = "RUNNING"
        elif has_deploy_success:
            db["capsules"][raw_capsule]["status"] = "SUCCESS"
        else:
            db["capsules"][raw_capsule]["status"] = "RUNNING"
        # ----------------------------------------------

        # 3. GUARDAR JSON ACTUALIZADO
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(db, f, ensure_ascii=False, indent=4)
            f.flush()
            os.fsync(f.fileno())

        # 4. GENERAR HTML DESDE CERO
        table_rows = ""
        for cap_key, cap_val in db["capsules"].items():
            cap_hash = hashlib.md5(cap_key.encode()).hexdigest()[:8]
            stat_txt, stat_css = get_status_html(cap_val["status"])
            
            table_rows += f'<tr id="cap_{cap_hash}" class="capsule-row" onclick="toggleDetails(\'{cap_hash}\')">\n'
            table_rows += f'<td><span id="arr_{cap_hash}" class="arrow">▶</span> <b>{cap_key}</b></td>\n'
            table_rows += f'<td>{cap_val["last_job"]}</td>\n'
            table_rows += f'<td><span class="status-badge {stat_css}">{stat_txt}</span></td>\n'
            table_rows += f'<td>{cap_val["time"]}</td>\n</tr>\n'
            table_rows += f'<tr id="det_{cap_hash}" class="detail-row"><td colspan="4"><div class="detail-container"><table class="nested-table">\n'
            table_rows += f'<thead><tr><th>Job</th><th>Stage</th><th>Estado</th><th>Hora</th><th>Link</th></tr></thead>\n<tbody>\n'
            
            for j_key, j_val in cap_val["jobs"].items():
                j_txt, j_css = get_status_html(j_val["status"])
                table_rows += f'<tr><td>{j_key}</td><td>{j_val["stage"]}</td><td><span class="status-badge {j_css}">{j_txt}</span></td>'
                table_rows += f'<td>{j_val["time"]}</td><td><a href="{j_val["url"]}" target="_blank" class="log-link">Ver Log</a></td></tr>\n'
                
            table_rows += '</tbody></table></div></td></tr>\n'

        # Pegar las variables en la plantilla (usando .replace para seguridad con el CSS)
        final_html = HTML_TEMPLATE.replace("[[PIPELINE_ID]]", str(db["pipeline_id"]))
        final_html = final_html.replace("[[ARCHITECTURE]]", str(db["architecture"]))
        final_html = final_html.replace("[[SCOPE]]", str(db["scope"]))
        final_html = final_html.replace("[[START_TIME]]", str(db["start_time"]))
        final_html = final_html.replace("[[TABLE_ROWS]]", table_rows)

        # 5. ESCRIBIR HTML
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(final_html)
            f.flush()
            os.fsync(f.fileno())
            
        print(f"🔄 [DASHBOARD] Actualizado: {safe_job_name} ({data['status'].upper()})")

    except Exception as e:
        print(f"⚠️ [DASHBOARD] Error crítico: {e}")
    finally:
        try: os.rmdir(lock_path)
        except: pass

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--capsule", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--status", required=True)
    args = parser.parse_args()

    job_real_name = os.environ.get("CI_JOB_NAME", "unknown")
    raw_name = os.path.basename(args.capsule.rstrip('/'))
    capsule_name = raw_name.replace("extracted_", "", 1) if raw_name.startswith("extracted_") else raw_name

    data = {
        "capsule": capsule_name,
        "stage": args.stage,
        "job_name": job_real_name,
        "status": args.status,
        "job_url": os.environ.get("CI_JOB_URL", "#")
    }
    
    update_live_dashboard(data)

if __name__ == "__main__":
    main()