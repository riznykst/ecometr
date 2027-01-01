import os, sys, tempfile, json
from dataclasses import asdict
from flask import Flask, request, jsonify
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'packages', 'fa-audit-core'))
from ecometr_fa_pipeline import analyze_leaf_image, run_synthetic_demo
app = Flask(__name__)
@app.get('/health')
def health(): return jsonify(ok=True, service='ecometr')
@app.get('/')
def index():
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EcoMetr</title></head>
<body style="font-family:system-ui;max-width:720px;margin:40px auto;padding:0 16px">
<h1>EcoMetr</h1><p>Upload a photo of an <i>Acer platanoides</i> leaf on the A4 calibration sheet. Fluctuating asymmetry (Palmer formula), grade 1-5. Without a Gemini key the audit is GEMINI_SKIPPED; metrology is unchanged.</p>
<input type="file" id="f" accept="image/*"><button onclick="go()">Analyze</button><pre id="out"></pre>
<script>async function go(){const f=document.getElementById('f').files[0];if(!f)return;const d=new FormData();d.append('image',f);document.getElementById('out').textContent='Analyzing...';const r=await fetch('/api/analyze',{method:'POST',body:d});document.getElementById('out').textContent=JSON.stringify(await r.json(),null,2);}</script>
</body></html>'''
@app.post('/api/analyze')
def analyze():
    f = request.files.get('image')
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
