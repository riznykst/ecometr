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
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EcoMetr — leaf fluctuating asymmetry biomonitoring</title>
<style>
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:820px;margin:40px auto;padding:0 16px;line-height:1.55;color:#17201a}
h1{margin-bottom:4px} h2{margin-top:32px} .lead{font-size:1.08rem;color:#33473a}
.card{border:1px solid #cfd8d1;border-radius:12px;padding:16px 18px;margin:16px 0;background:#f7faf7}
.video{aspect-ratio:16/9;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;border:2px dashed #8aa892;border-radius:12px;background:#eef4ef;color:#33473a;text-align:center;padding:20px}
.video .play{font-size:2.2rem;line-height:1}
a.button{display:inline-block;background:#17633a;color:#fff;text-decoration:none;padding:10px 16px;border-radius:8px;font-weight:600}
button{background:#17633a;color:#fff;border:0;padding:9px 16px;border-radius:8px;font-weight:600;cursor:pointer}
pre{white-space:pre-wrap;word-break:break-word;background:#f4f4f4;padding:12px;border-radius:8px}
ol li,ul li{margin:6px 0} .note{color:#5a6b5f;font-size:.95rem}
</style></head>
<body>
<h1>EcoMetr</h1>
<p class="lead">Biomonitoring of Norway maple (<i>Acer platanoides</i>) by fluctuating asymmetry of its leaves — a photo on a printed A4 calibration sheet becomes a reproducible 1–5 environmental quality grade.</p>

<h2>Why</h2>
<p>Plants develop under the conditions where they grow. When air, soil or water pollution, drought or other stress disturb development, a leaf that should be bilaterally symmetric grows slightly asymmetric. This small random deviation from symmetry is called <strong>fluctuating asymmetry (FA)</strong>. It is a classic, low-cost bioindication method: the tree itself integrates the environmental load over the whole growing season, so no laboratory chemistry is needed for a first screening of a site.</p>
<p><i>Acer platanoides</i> is used because it is a common street and park tree across Europe, easy to identify, and its large palmate leaf has clear left–right paired landmarks. Comparing FA grades between streets, parks and reference sites shows where urban stress is higher and where it is not.</p>

<h2>How</h2>
<ol>
<li><strong>Print the A4 calibration sheet</strong> at 100% scale (no “fit to page”). It carries four ArUco markers (DICT_4X4_50) that fix scale and perspective in the photo.</li>
<li><strong>Place one leaf flat</strong> in the centre of the sheet and photograph it from directly above, with all four markers visible.</li>
<li><strong>Upload the photo below.</strong> EcoMetr detects the markers, calibrates millimetres, segments the leaf and measures five paired left/right traits.</li>
<li><strong>Palmer formula.</strong> For each trait, FA is the relative left–right difference; the five traits are combined into one integral FA index. Metrology is deterministic code — it is never overwritten by a language model.</li>
<li><strong>Grade 1–5.</strong> The integral index is mapped to a five-point scale: 1 = clean / normal, 5 = very polluted / critical level.</li>
<li><strong>Calibration gate.</strong> If calibration error exceeds 1.0%, the record is marked <code>needs_review</code> (<code>REJECTED_CALIBRATION</code>) instead of being silently accepted.</li>
<li><strong>Gemini quality gate.</strong> A second, semantic layer (Gemini) checks species match, occlusion and damage and gives field advice. It can only flag a record for review — it cannot change the Palmer values, leaf area, the five traits or the 1–5 grade. Without a Gemini key the audit is reported honestly as <code>GEMINI_SKIPPED</code> and the metrology result is unchanged.</li>
</ol>

<h2>Demo video</h2>
<div class="video" role="img" aria-label="Demo video placeholder">
<div class="play">▶</div>
<div><strong>Demo video coming soon</strong></div>
<div class="note">A short walkthrough — print the sheet, photograph a leaf, read the grade — will appear here.</div>
</div>

<h2>A4 calibration sheet</h2>
<div class="card">
<p>Download the printable template, print it at <strong>100% scale</strong> on A4 (210×297&nbsp;mm), and place the leaf in the centre with all four ArUco markers visible in the photo.</p>
<p><a class="button" href="/testdata/A4_Calibration_Sheet_ArUco_DICT_4X4_50.pdf" download>Download A4 calibration sheet (PDF)</a></p>
</div>

<h2>Analyze a leaf</h2>
<p>Upload a photo of an <i>Acer platanoides</i> leaf on the A4 calibration sheet.</p>
<input type="file" id="f" accept="image/*"><button onclick="go()">Analyze</button><pre id="out"></pre>
<p class="note">Result fields include the five paired traits, integral FA index, leaf and hole area, calibration error, 1–5 quality grade and the Gemini audit status.</p>
<script>async function go(){const f=document.getElementById('f').files[0];if(!f)return;const d=new FormData();d.append('image',f);document.getElementById('out').textContent='Analyzing...';const r=await fetch('/api/analyze',{method:'POST',body:d});document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2);}</script>
</body></html>'''

@app.post('/api/analyze')
def analyze():
    f = request.files.get('image') or request.files.get('file')
    if not f: return jsonify(error='image required'), 400
    suffix = os.path.splitext(f.filename or 'leaf.jpg')[1] or '.jpg'
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as t:
        f.save(t.name); path=t.name
    try:
        return jsonify(asdict(analyze_leaf_image(path)))
    except Exception as e:
        return jsonify(error=str(e)), 422
    finally:
        os.unlink(path)
@app.get('/api/demo')
def demo(): return jsonify(asdict(run_synthetic_demo()))
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
