import os, sys, tempfile, json
from dataclasses import asdict
from flask import Flask, request, jsonify, send_file, abort
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'packages', 'fa-audit-core'))
from ecometr_fa_pipeline import analyze_leaf_image, run_synthetic_demo
app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
A4_TEMPLATE_PATH = os.path.join(
    BASE_DIR, '..', 'testdata', 'A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf'
)

def honest_result(result):
    """Never let a skipped/failed Gemini audit read as full validation."""
    data = asdict(result)
    audit_status = (data.get('gemini_audit') or {}).get('status')
    if audit_status == 'GEMINI_SKIPPED':
        data['notes'] = (
            'Metrology only: semantic Gemini check was NOT performed '
            '(GEMINI_SKIPPED, no API key). This is not full validation.'
        )
    elif audit_status == 'GEMINI_ERROR':
        data['record_status'] = 'needs_review'
        data['notes'] = (
            'Gemini audit failed (GEMINI_ERROR); record sent for review. '
            'This is not full validation.'
        )
    if data.get('status') == 'REJECTED_CALIBRATION':
        data['record_status'] = 'needs_review'
    return data

@app.get('/health')
def health(): return jsonify(ok=True, service='ecometr')

@app.get('/testdata/A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf')
def a4_template():
    if not os.path.isfile(A4_TEMPLATE_PATH):
        abort(404)
    return send_file(
        A4_TEMPLATE_PATH,
        mimetype='application/pdf',
        as_attachment=True,
        download_name='A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf',
    )

@app.get('/')
def index():
    form = """
<div class="card">
<h2>Analyze a leaf</h2>
<p>Upload a photo of an <i>Acer platanoides</i> leaf flat in the centre of the A4 calibration sheet, all four ArUco markers visible.</p>
<input type="file" class="leaf-file" accept="image/*"><button onclick="go(this)">Analyze</button><pre class="out"></pre>
<p class="note">Result: five paired traits, integral FA index, leaf and hole area, calibration error, 1-5 quality grade, Gemini audit status.</p>
<p class="note">No maple leaf or printer at hand? Open a clickable example response:</p>
<p><button type="button" onclick="preset(this,'clean')">Example: clean leaf</button>
<button type="button" onclick="preset(this,'rejected-calibration')">Example: rejected calibration</button></p>
</div>
"""
    a4 = """
<div class="card">
<h2>A4 calibration sheet</h2>
<p>Download the printable template, print at <strong>100% scale</strong> on A4 (210x297&nbsp;mm), place the leaf in the centre.</p>
<p><a class="button" href="/testdata/A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf" download>Download A4 calibration sheet (PDF)</a></p>
</div>
"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EcoMetr - leaf fluctuating asymmetry biomonitoring</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:820px;margin:40px auto;padding:0 16px;line-height:1.55;color:#17201a}}
h1{{margin-bottom:4px}} h2{{margin-top:28px}} .lead{{font-size:1.08rem;color:#33473a}}
.card{{border:1px solid #cfd8d1;border-radius:12px;padding:16px 18px;margin:16px 0;background:#f7faf7}}
.video{{aspect-ratio:16/9;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;border:2px dashed #8aa892;border-radius:12px;background:#eef4ef;color:#33473a;text-align:center;padding:20px}}
a.button{{display:inline-block;background:#17633a;color:#fff;text-decoration:none;padding:10px 16px;border-radius:8px;font-weight:600}}
button{{background:#17633a;color:#fff;border:0;padding:9px 16px;border-radius:8px;font-weight:600;cursor:pointer}}
pre{{white-space:pre-wrap;word-break:break-word;background:#f4f4f4;padding:12px;border-radius:8px}}
li{{margin:6px 0}} .note{{color:#5a6b5f;font-size:.95rem}}
</style></head><body>
<h1>EcoMetr</h1>
<p class="lead">Biomonitoring of Norway maple (<i>Acer platanoides</i>) by fluctuating asymmetry of its leaves: a photo on a printed A4 calibration sheet becomes a reproducible 1-5 environmental quality grade.</p>
<p class="note">Source code: <a href="https://github.com/riznykst/ecometr" target="_blank" rel="noopener noreferrer">github.com/riznykst/ecometr</a></p>
{form}
{a4}
<h2>Why</h2>
<p>Plants develop under the conditions where they grow. When pollution, drought or other stress disturb development, a leaf that should be bilaterally symmetric grows slightly asymmetric. This small random deviation is <strong>fluctuating asymmetry (FA)</strong>, a classic low-cost bioindication method: the tree integrates environmental load over the whole growing season, so no laboratory chemistry is needed for a first screening of a site.</p>
<p><i>Acer platanoides</i> is a common street and park tree across Europe, easy to identify, with clear left-right paired landmarks. Comparing FA grades between streets, parks and reference sites shows where urban stress is higher.</p>
<h2>How</h2>
<ol>
<li><strong>Print the A4 sheet</strong> at 100% scale. Four ArUco markers (DICT_4X4_50) fix scale and perspective.</li>
<li><strong>Place one leaf flat</strong> in the centre, photograph from directly above, all markers visible.</li>
<li><strong>Upload the photo.</strong> EcoMetr calibrates millimetres, segments the leaf, measures five paired left/right traits.</li>
<li><strong>Palmer formula:</strong> relative left-right difference per trait, combined into one integral FA index. Deterministic metrology, never overwritten by a language model.</li>
<li><strong>Grade 1-5:</strong> 1 = clean / normal, 5 = very polluted / critical.</li>
<li><strong>Calibration gate:</strong> error over 1.0% marks the record <code>needs_review</code> (<code>REJECTED_CALIBRATION</code>).</li>
<li><strong>Gemini quality gate:</strong> semantic check of species, occlusion and damage; it can only flag for review, never change Palmer values, area, traits or grade. Without a key: <code>GEMINI_SKIPPED</code>.</li>
</ol>
<h2>Demo video</h2>
<div class="video"><div style="font-size:2.2rem">&#9654;</div><strong>Demo video coming soon</strong><div class="note">Print the sheet, photograph a leaf, read the grade.</div></div>
{form}
{a4}
<h2>Scientific background</h2>
<p>Fluctuating asymmetry has been used for decades to assess developmental stability and environmental quality in woody plants, and its reliability is actively debated - which is why EcoMetr uses blind, reproducible measurement, a calibration gate and honest quality flags instead of manual scoring.</p>
<ul>
<li>Gavrikov, D. E. (2025). Experimental Warming Does Not Change Fluctuating Asymmetry in Three Willow Species. <i>Ecology and Evolution</i>. <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC12665475/">Read the open-access paper</a></li>
<li>Methodology collection (project Drive): assessment of environmental quality by fluctuating asymmetry of woody plants, leaf asymmetry handbook, leaf area determination. <a href="https://drive.google.com/drive/folders/0B-pmkf6zp171bWhTTzFqbUhZMGM?resourcekey=0-1rOueYN8mwRYCUhycbbMQQ">Open the methodology folder</a></li>
<li>Kyiv field data: dynamics of <i>Acer platanoides</i> leaf FA. <a href="https://www.google.com/maps/d/edit?mid=1esF3dEQDl5jDIl1_GCRTwKxRNQw">Open the map</a></li>
</ul>
<script>async function go(btn){{const card=btn.closest('.card');const f=card.querySelector('.leaf-file').files[0];const out=card.querySelector('.out');if(!f)return;const d=new FormData();d.append('image',f);out.textContent='Analyzing...';const r=await fetch('/api/analyze',{{method:'POST',body:d}});out.textContent=JSON.stringify(await r.json(),null,2);}}
async function preset(btn,name){{const card=btn.closest('.card');const out=card.querySelector('.out');out.textContent='Loading example...';const r=await fetch('/api/demo/'+name);out.textContent=JSON.stringify(await r.json(),null,2);}}</script>
</body></html>"""

@app.post('/api/analyze')
def analyze():
    f = request.files.get('image') or request.files.get('file')
    if not f: return jsonify(error='image required'), 400
    suffix = os.path.splitext(f.filename or 'leaf.jpg')[1] or '.jpg'
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as t:
        f.save(t.name); path=t.name
    try:
        return jsonify(honest_result(analyze_leaf_image(path)))
    except Exception as e:
        return jsonify(error=str(e)), 422
    finally:
        os.unlink(path)
@app.get('/api/demo')
def demo(): return jsonify(honest_result(run_synthetic_demo()))

@app.get('/api/demo/clean')
def demo_clean():
    data = honest_result(run_synthetic_demo())
    data['example'] = 'clean_leaf'
    data['example_note'] = 'Illustrative example response, not a field measurement.'
    return jsonify(data)

@app.get('/api/demo/rejected-calibration')
def demo_rejected_calibration():
    data = honest_result(run_synthetic_demo())
    data.update(
        example='rejected_calibration',
        example_note='Illustrative negative-path example, not a field measurement.',
        status='REJECTED_CALIBRATION',
        record_status='needs_review',
        calibration_error_pct=2.4,
        notes=(
            'Retake required (calibration error 2.4% > 1.0%). '
            'Semantic Gemini check was NOT performed (GEMINI_SKIPPED). '
            'This is not full validation.'
        ),
    )
    return jsonify(data)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
