#!/usr/bin/env python3
"""Generate MODUL_PRAKTIKUM_K3S_IOT_V2.pdf following the official PENS module template."""

import base64
import html
import os
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(SCRIPT_DIR, "pens_logo.png")
DEFAULT_OUTPUT = os.path.join(REPO_ROOT, "MODUL_PRAKTIKUM_K3S_IOT_V2.pdf")


def read_repo_file(rel_path: str) -> str:
    """Read an exact file from the repository for verified code listings."""
    full_path = os.path.join(REPO_ROOT, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read().strip("\n")


def load_logo_b64() -> str:
    """Load the PENS logo PNG as a base64 string for running PDF page headers."""
    with open(LOGO_PATH, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def code_box(text: str, label: str = "", long: bool = False) -> str:
    """Render a clean bordered code/command box matching the PENS template."""
    lbl_html = f'<p class="file-label">{label}</p>' if label else ""
    cls = "code long-code" if long else "code"
    return f'{lbl_html}<pre class="{cls}">{html.escape(text.strip(chr(10)))}</pre>'


def table(headers: list[str], rows: list[list[str]], col_widths: list[str] | None = None, caption: str = "") -> str:
    """Render a PENS-blue header bordered table with alternating light-blue rows."""
    cap = f'<p class="tbl-cap">{caption}</p>' if caption else ""
    ths = []
    for idx, h in enumerate(headers):
        style = f' style="width:{col_widths[idx]}"' if col_widths and idx < len(col_widths) else ""
        ths.append(f"<th{style}>{h}</th>")
    trs = [f"<tr>{''.join(f'<td>{cell}</td>' for cell in row)}</tr>" for row in rows]
    return f'{cap}<table><thead><tr>{"".join(ths)}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


def callout_box(title: str, body_html: str) -> str:
    """Render a soft-blue academic callout box matching Section 1 of the template."""
    return (
        '<div class="callout">'
        f'<span class="callout-title">{title}</span> {body_html}'
        "</div>"
    )


def study_case_box(title: str, body_html: str) -> str:
    """Render a two-tone Studi Kasus banner box matching Sections 4 and 5 of the template."""
    return (
        '<div class="case-box">'
        f'<div class="case-head">{title}</div>'
        f'<div class="case-body">{body_html}</div>'
        "</div>"
    )


def arch_svg() -> str:
    """Render a crisp vector architecture diagram of the k3s_iot pipeline."""
    return """
<div class="diagram-wrap">
  <svg viewBox="0 0 760 302" width="100%" xmlns="http://www.w3.org/2000/svg" style="font-family:'DejaVu Sans',sans-serif;">
    <defs>
      <marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
        <polygon points="0 0, 8 3, 0 6" fill="#14487a"/>
      </marker>
    </defs>

    <!-- Outer containers -->
    <rect x="6" y="8" width="182" height="118" rx="4" fill="#f8fafc" stroke="#64748b" stroke-dasharray="4 3"/>
    <text x="14" y="23" font-size="9.2" font-weight="700" fill="#1e293b">Host / Perangkat Edge</text>

    <rect x="242" y="8" width="512" height="286" rx="4" fill="#f8fafc" stroke="#14487a" stroke-dasharray="5 3"/>
    <text x="252" y="23" font-size="9.2" font-weight="700" fill="#14487a">Klaster K3s Single-Node (Ubuntu Server)</text>

    <rect x="6" y="156" width="182" height="138" rx="4" fill="#f8fafc" stroke="#64748b" stroke-dasharray="4 3"/>
    <text x="14" y="171" font-size="9.2" font-weight="700" fill="#1e293b">Operator &amp; Pengguna</text>

    <!-- Simulator box -->
    <rect x="14" y="33" width="166" height="84" rx="3" fill="#eaf0fa" stroke="#14487a" stroke-width="1.2"/>
    <text x="97" y="49" font-size="8.8" font-weight="700" text-anchor="middle" fill="#0f172a">esp32_simulator/main.py</text>
    <text x="97" y="64" font-size="7.8" text-anchor="middle" fill="#334155">3 Sensor DHT22 Virtual</text>
    <text x="97" y="77" font-size="7.8" text-anchor="middle" fill="#334155">core-network | storage | power-ups</text>
    <text x="97" y="91" font-size="7.7" text-anchor="middle" fill="#14487a">MQTT v5.0, QoS=1, seq, ts_ms</text>
    <text x="97" y="105" font-size="7.5" text-anchor="middle" fill="#475569">Normal / --temp / --mode flood</text>

    <!-- Operator / Browser boxes -->
    <rect x="14" y="182" width="166" height="44" rx="3" fill="#ffffff" stroke="#14487a" stroke-width="1.2"/>
    <text x="97" y="200" font-size="8.5" font-weight="700" text-anchor="middle" fill="#0f172a">scripts/export_csv.py</text>
    <text x="97" y="214" font-size="7.5" text-anchor="middle" fill="#334155">port-forward :8086 (CSV 9 col)</text>

    <rect x="14" y="238" width="166" height="44" rx="3" fill="#ffffff" stroke="#14487a" stroke-width="1.2"/>
    <text x="97" y="256" font-size="8.5" font-weight="700" text-anchor="middle" fill="#0f172a">Browser / curl API</text>
    <text x="97" y="270" font-size="7.5" text-anchor="middle" fill="#334155">http://localhost:80 (admin/admin123)</text>

    <!-- Mosquitto -->
    <rect x="256" y="33" width="222" height="84" rx="3" fill="#eaf0fa" stroke="#14487a" stroke-width="1.2"/>
    <text x="367" y="49" font-size="8.8" font-weight="700" text-anchor="middle" fill="#0f172a">Mosquitto 2.0 (01-mosquitto.yaml)</text>
    <text x="367" y="64" font-size="7.9" text-anchor="middle" fill="#334155">Service NodePort 31883 -&gt; 1883</text>
    <text x="367" y="77" font-size="7.9" text-anchor="middle" fill="#334155">allow_anonymous true | persistence false</text>
    <text x="367" y="92" font-size="7.7" text-anchor="middle" fill="#14487a">Shared Sub: $share/processor-group/</text>
    <text x="367" y="105" font-size="7.7" text-anchor="middle" fill="#14487a">datacenter/# (round-robin)</text>

    <!-- Processor -->
    <rect x="510" y="33" width="232" height="84" rx="3" fill="#14487a" stroke="#0f172a" stroke-width="1.2"/>
    <text x="626" y="49" font-size="8.8" font-weight="700" text-anchor="middle" fill="#ffffff">iot-processor (03-processor.yaml)</text>
    <text x="626" y="64" font-size="7.9" text-anchor="middle" fill="#e2e8f0">Deployment + HPA (05): 2..6 Pod (50% CPU)</text>
    <text x="626" y="77" font-size="7.9" text-anchor="middle" fill="#e2e8f0">Limit 128Mi | maxUnavailable=0 | /tmp/mqtt_ready</text>
    <text x="626" y="91" font-size="7.7" text-anchor="middle" fill="#fde047">wait_for_influxdb() -&gt; /ping retry 2s</text>
    <text x="626" y="105" font-size="7.7" text-anchor="middle" fill="#e2e8f0">Tag: processed_by, app_version, status</text>

    <!-- Grafana -->
    <rect x="256" y="156" width="222" height="96" rx="3" fill="#eaf0fa" stroke="#14487a" stroke-width="1.2"/>
    <text x="367" y="173" font-size="8.8" font-weight="700" text-anchor="middle" fill="#0f172a">Grafana 13.3.2 (04-grafana.yaml)</text>
    <text x="367" y="188" font-size="7.9" text-anchor="middle" fill="#334155">Deployment Recreate + grafana-pvc (1Gi RWO)</text>
    <text x="367" y="202" font-size="7.9" text-anchor="middle" fill="#334155">ConfigMap Provisioning (6 Panel, now-5m, 5s)</text>
    <text x="367" y="216" font-size="7.9" text-anchor="middle" fill="#14487a">Service ClusterIP :3000 &lt;- Traefik Ingress :80</text>
    <text x="367" y="231" font-size="7.6" text-anchor="middle" fill="#475569">Kredensial &amp; Token via 00-secrets.yaml</text>

    <!-- InfluxDB -->
    <rect x="510" y="156" width="232" height="96" rx="3" fill="#eaf0fa" stroke="#14487a" stroke-width="1.2"/>
    <text x="626" y="173" font-size="8.8" font-weight="700" text-anchor="middle" fill="#0f172a">InfluxDB 2.7 (02-influxdb.yaml)</text>
    <text x="626" y="188" font-size="7.9" text-anchor="middle" fill="#334155">StatefulSet: influxdb-0 | ClusterIP :8086</text>
    <text x="626" y="202" font-size="7.9" text-anchor="middle" fill="#334155">PVC: influxdb-data (1Gi local-path RWO)</text>
    <text x="626" y="216" font-size="7.7" text-anchor="middle" fill="#14487a">Org: iot-org | Bucket: data-sensor</text>
    <text x="626" y="230" font-size="7.5" text-anchor="middle" fill="#475569">Tags: sensor_id, zone, processed_by, status</text>
    <text x="626" y="243" font-size="7.5" text-anchor="middle" fill="#475569">Fields: temperature, humidity, seq, client_ts_ms</text>

    <!-- Control Plane footer bar inside K3s box -->
    <rect x="256" y="262" width="486" height="22" rx="3" fill="#ffffff" stroke="#94a3b8"/>
    <text x="499" y="276" font-size="7.9" font-weight="700" text-anchor="middle" fill="#334155">Control Plane K3s: API Server | ReplicaSet Controller | Scheduler | Kubelet | Metrics Server</text>

    <!-- Arrows -->
    <line x1="180" y1="75" x2="254" y2="75" stroke="#14487a" stroke-width="1.5" marker-end="url(#arr)"/>
    <text x="215" y="67" font-size="7.5" font-weight="700" text-anchor="middle" fill="#14487a">:31883</text>

    <line x1="478" y1="75" x2="508" y2="75" stroke="#14487a" stroke-width="1.5" marker-end="url(#arr)"/>

    <line x1="626" y1="117" x2="626" y2="154" stroke="#14487a" stroke-width="1.5" marker-end="url(#arr)"/>
    <text x="668" y="139" font-size="7.5" font-weight="700" fill="#14487a">HTTP :8086</text>

    <line x1="510" y1="204" x2="480" y2="204" stroke="#14487a" stroke-width="1.5" marker-end="url(#arr)"/>
    <text x="494" y="197" font-size="7.3" font-weight="700" text-anchor="middle" fill="#14487a">Flux</text>

    <line x1="256" y1="260" x2="182" y2="260" stroke="#14487a" stroke-width="1.5" marker-end="url(#arr)"/>
    <text x="215" y="253" font-size="7.5" font-weight="700" text-anchor="middle" fill="#14487a">:80</text>

    <!-- Clean corridor dashed export path -->
    <path d="M 510 170 L 494 170 L 494 136 L 215 136 L 215 204 L 182 204" fill="none" stroke="#14487a" stroke-width="1.3" stroke-dasharray="3 2" marker-end="url(#arr)"/>
    <text x="355" y="131" font-size="7.3" font-weight="700" text-anchor="middle" fill="#14487a">Flux Query API (kubectl port-forward :8086)</text>
  </svg>
  <p class="fig-cap">Gambar 1. Arsitektur Data Plane dan Control Plane pada sistem monitoring ruang server <code>k3s_iot</code>.</p>
</div>
"""


def build_css(logo_b64: str) -> str:
    """Construct PENS-template CSS matching Pertemuan 09 layout cleanly."""
    return f"""
@page {{
  size: A4;
  margin: 30mm 16mm 16mm 16mm;
  @top-left {{
    content: "Workshop Edge Computing\\AProgram Studi Teknologi Rekayasa Internet - Politeknik Elektronika Negeri Surabaya\\AModul Praktikum: Edge Orchestration dengan K3s (k3s_iot)";
    white-space: pre-wrap;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.1pt;
    line-height: 1.32;
    color: #111827;
    vertical-align: middle;
  }}
  @top-right {{
    content: "";
    display: inline-block;
    width: 34mm;
    height: 14mm;
    background-image: url("data:image/png;base64,{logo_b64}");
    background-size: contain;
    background-repeat: no-repeat;
    background-position: right center;
    vertical-align: middle;
  }}
  @bottom-right {{
    content: "Halaman " counter(page) " dari " counter(pages);
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.2pt;
    color: #4b5563;
  }}
}}
@page :first {{
  margin-top: 25mm;
  @top-left {{
    content: "Workshop Edge Computing\\AProgram Studi Teknologi Rekayasa Internet - Politeknik Elektronika Negeri Surabaya";
    white-space: pre-wrap;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.6pt;
    line-height: 1.35;
    color: #111827;
    vertical-align: middle;
  }}
}}
* {{ box-sizing: border-box; }}
body {{
  font-family: "DejaVu Serif", "Liberation Serif", serif;
  font-size: 9.5pt;
  line-height: 1.44;
  color: #111827;
  margin: 0;
  padding: 0;
  text-align: justify;
}}
.doc-kicker {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 13pt;
  font-weight: 400;
  color: #111827;
  margin: 0 0 2px 0;
  text-align: left;
}}
h1.doc-title {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 14.5pt;
  font-weight: 700;
  line-height: 1.25;
  color: #0f172a;
  margin: 0 0 5px 0;
  text-align: left;
}}
.doc-authors {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 8.3pt;
  color: #334155;
  margin: 0 0 11px 0;
  padding-bottom: 6px;
  border-bottom: 1.2px solid #94a3b8;
  text-align: left;
}}
h2.sec-head {{
  font-family: "DejaVu Serif", serif;
  font-size: 10.8pt;
  font-weight: 700;
  color: #000000;
  text-transform: uppercase;
  margin: 14px 0 6px 0;
  break-after: avoid;
  text-align: left;
}}
h3.part-head {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 10.2pt;
  font-weight: 700;
  color: #14487a;
  margin: 13px 0 5px 0;
  break-after: avoid;
  text-align: left;
}}
p {{
  margin: 0 0 6.5px 0;
}}
p.indent {{
  text-indent: 1.8em;
}}
ul.sq {{
  list-style-type: square;
  margin: 3px 0 8px 0;
  padding-left: 20px;
}}
ul.disc {{
  list-style-type: disc;
  margin: 3px 0 8px 0;
  padding-left: 20px;
}}
ol.num {{
  margin: 3px 0 8px 0;
  padding-left: 20px;
}}
li {{
  margin-bottom: 3px;
}}
.step-item {{
  margin: 8px 0 5px 0;
  padding-left: 22px;
  position: relative;
}}
.step-letter {{
  position: absolute;
  left: 0;
  top: 0;
  font-weight: 700;
  color: #0f172a;
}}
.step-title {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 9.6pt;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 4px 0;
  break-after: avoid;
  text-align: left;
}}
.callout {{
  background: #eaf0fa;
  border: 1px solid #8eaad0;
  padding: 8px 11px;
  margin: 7px 0 8px 0;
  font-size: 9.0pt;
  line-height: 1.4;
  break-inside: avoid;
}}
.callout-title {{
  font-weight: 700;
  color: #14487a;
}}
.case-box {{
  border: 1px solid #14487a;
  margin: 6px 0 9px 0;
  break-inside: avoid;
}}
.case-head {{
  background: #14487a;
  color: #ffffff;
  font-family: "DejaVu Sans", sans-serif;
  font-size: 9.2pt;
  font-weight: 700;
  padding: 4px 9px;
  text-align: left;
}}
.case-body {{
  background: #eaf0fa;
  color: #111827;
  padding: 6px 9px;
  font-size: 8.9pt;
  line-height: 1.38;
}}
p.file-label {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 8.5pt;
  font-weight: 700;
  color: #14487a;
  margin: 7px 0 2px 0;
  break-after: avoid;
  text-align: left;
}}
code {{
  font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
  font-size: 8.2pt;
  background: #f1f5f9;
  padding: 0.5px 3px;
  border-radius: 2px;
  color: #0f172a;
}}
code.nw {{
  white-space: nowrap;
}}
th code {{
  background: rgba(255, 255, 255, 0.18);
  color: #ffffff;
}}
pre.code {{
  font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
  font-size: 7.15pt;
  line-height: 1.25;
  background: #ffffff;
  border: 1px solid #1f2937;
  padding: 4.5px 7.5px;
  margin: 3px 0 7px 0;
  white-space: pre-wrap;
  word-break: break-word;
  color: #000000;
  text-align: left;
  break-inside: avoid;
}}
ol.refs li {{
  text-align: left;
  overflow-wrap: anywhere;
}}
pre.long-code {{
  break-inside: auto;
}}
.diagram-wrap {{
  margin: 7px 0 9px 0;
  break-inside: avoid;
}}
p.fig-cap {{
  font-style: italic;
  font-size: 8.6pt;
  text-align: center;
  margin: 3px 0 6px 0;
  color: #1e293b;
}}
p.tbl-cap {{
  font-family: "DejaVu Sans", sans-serif;
  font-size: 8.8pt;
  font-weight: 700;
  color: #0f172a;
  margin: 8px 0 3px 0;
  break-after: avoid;
  text-align: left;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  margin: 3px 0 9px 0;
  font-size: 8.1pt;
  line-height: 1.32;
}}
thead {{ display: table-header-group; }}
tr {{ break-inside: avoid; }}
th {{
  background: #14487a;
  color: #ffffff;
  font-family: "DejaVu Sans", sans-serif;
  font-weight: 700;
  text-align: left;
  padding: 5px 7px;
  border: 1px solid #14487a;
}}
td {{
  padding: 4.5px 7px;
  border: 1px solid #8eaad0;
  vertical-align: top;
  text-align: left;
}}
tbody tr:nth-child(even) td {{
  background: #f2f6fc;
}}
"""


def build_html() -> str:
    """Assemble the complete, sequentially runnable module matching the PENS template."""
    logo_b64 = load_logo_b64()

    gitignore = read_repo_file(".gitignore")
    sim_req = read_repo_file("esp32_simulator/requirements.txt")
    sim_py = read_repo_file("esp32_simulator/main.py")
    proc_req = read_repo_file("processor/requirements.txt")
    proc_df = read_repo_file("processor/Dockerfile")
    proc_py = read_repo_file("processor/processor.py")
    build_sh = read_repo_file("scripts/build_and_import.sh")
    export_py = read_repo_file("scripts/export_csv.py")
    dash_json = read_repo_file("grafana/dashboards/iot-datacenter.json")
    mosq_conf = read_repo_file("docker-lab/mosquitto.conf")
    ds_yaml = read_repo_file("docker-lab/grafana/provisioning/datasources/datasource.yaml")
    db_yaml = read_repo_file("docker-lab/grafana/provisioning/dashboards/dashboards.yaml")
    dc_yaml = read_repo_file("docker-lab/docker-compose.yml")
    sec_yaml = read_repo_file("k3s/00-secrets.yaml")
    mosq_yaml = read_repo_file("k3s/01-mosquitto.yaml")
    inf_yaml = read_repo_file("k3s/02-influxdb.yaml")
    proc_yaml = read_repo_file("k3s/03-processor.yaml")
    graf_yaml = read_repo_file("k3s/04-grafana.yaml")
    hpa_yaml = read_repo_file("k3s/05-processor-hpa.yaml")
    sample_csv = read_repo_file("examples/sample_sensor_data.csv")

    sec = []

    # --- TITLE BLOCK ---
    sec.append("""
<div class="doc-kicker">Modul Praktikum</div>
<h1 class="doc-title">Edge Orchestration dengan K3s: Smart Datacenter DHT22 Monitoring (<code>k3s_iot</code>)</h1>
<div class="doc-authors">
  Disusun oleh Kelompok TRI PENS: <code>2423600032</code> Ganendra Wishnu Wardhana &bull;
  <code>2423600035</code> Muqsith Barru Pamungkas &bull;
  <code>2423600041</code> Laevis Uriah Bangun
</div>
""")

    # --- 1. TUJUAN ---
    sec.append('<h2 class="sec-head">1. TUJUAN</h2>')
    sec.append("""
<ul class="sq">
  <li>Mahasiswa mampu menjelaskan alasan arsitektural penggunaan orkestrasi <b>K3s</b> pada lapisan <i>edge</i> dibandingkan kontainer non-orkestrasi (Docker/Docker Compose) maupun klaster Kubernetes penuh (<code>kubeadm</code>), serta implikasi konsumsi RAM komponen observabilitas.</li>
  <li>Mahasiswa mampu membangun dari nol dan menjalankan pipeline telemetri 3 zona (<code>core-network</code>, <code>storage-area</code>, <code>power-ups</code>) secara berurutan dari simulator Python (<code>esp32_simulator/main.py</code>), broker lokal <b>Eclipse Mosquitto 2.0</b> (MQTT v5.0), worker <code>iot-processor</code>, <b>InfluxDB 2.7</b>, hingga dashboard <b>Grafana 13.3.2</b>.</li>
  <li>Mahasiswa mampu membuktikan kegagalan permanen kontainer tanpa orkestrator pada lab pembanding <code>docker-lab/</code>, lalu menguji tujuh skenario kendali K3s: <i>End-to-End Alerting</i>, <i>Self-Healing</i>, <i>Horizontal Scaling + Shared Subscription</i>, isolasi memori <code>OOMKilled 137</code>, <i>Rolling Update &amp; Rollback Zero-Downtime</i>, persistensi <i>stateful</i> <code>PVC</code>, dan <i>HPA Flood</i>.</li>
  <li>Mahasiswa mampu mengelola pengamanan akses layanan (<code>Secret</code>, <code>ClusterIP</code> vs <code>NodePort</code>/<code>Ingress</code>), menangani galat klaster (<i>cold-start</i>, <i>clock skew</i>, konflik strategi <code>Recreate</code>), serta mengekspor data deret waktu ke CSV 9 kolom.</li>
</ul>
""")

    sec.append(callout_box(
        "Kaitan dan Batas Ruang Lingkup:",
        "Modul ini mengintegrasikan akuisisi node dan broker MQTT dari modul sebelumnya ke dalam orkestrasi kontainer edge <b>K3s</b> untuk studi kasus <i>Smart Datacenter DHT22 Monitoring</i>. "
        "Tiga pilihan desain kunci diterapkan: (1) <b>Mosquitto lokal (NodePort 31883) + Simulator CLI</b> menggantikan Wokwi cloud dan public broker agar bebas blokir NAT/firewall serta mampu menghasilkan trafik terkontrol <code>--temp</code> dan <code>--mode flood</code>; "
        "(2) <b>InfluxDB 2.7 + Grafana 13.3.2</b> menggantikan Flask + SQLite untuk memahami skema TSDB dan kueri Flux (sehingga menaikkan batas minimum host ke <b>4 GB RAM</b>); dan "
        "(3) <b>Lab pembanding <code>docker-lab/</code></b> dijalankan lebih dulu sebelum K3s untuk memperlihatkan ketiadaan <i>self-healing</i> secara nyata. "
        "Praktikum berjalan pada klaster K3s single-node lokal tanpa TLS/autentikasi MQTT, tanpa <code>etcd</code> multi-node eksternal, dan tanpa perangkat ESP32 fisik."
    ))

    sec.append(callout_box(
        "Pembagian Kerja, Perangkat, dan Sumber Acuan:",
        "Pada tahap persiapan, satu anggota menyiapkan host Ubuntu Server, Python <code>.venv</code>, Docker Engine, K3s, dan firewall UFW; anggota kedua menyiapkan kode simulator, utilitas skrip, dan lab pembanding <code>docker-lab/</code>; anggota ketiga menyiapkan worker <code>processor/</code>, manifest YAML K3s (<code>00</code>–<code>05</code>), dan provisioning Grafana. "
        "Tujuh skenario uji dijalankan bersama secara berurutan. Angka acuan pada modul berasal dari eksekusi aktual pada VM uji <code>ganen-vm</code> (Ubuntu Linux, 8 vCPU, K3s <code>v1.37.3+k3s1</code>), serta merujuk dokumentasi resmi K3s, Kubernetes, OASIS MQTT v5.0 (§4.8.2), InfluxDB 2.7, dan Grafana."
    ))

    # --- 2. ALAT DAN BAHAN ---
    sec.append('<h2 class="sec-head">2. ALAT DAN BAHAN</h2>')
    sec.append("""
<ul class="disc">
  <li><b>Host / VM Edge Server:</b> PC atau VM Ubuntu Server 22.04/24.04/26.04 LTS dengan spesifikasi aman minimal <b>2 vCPU, 4 GB RAM, dan 20 GB Disk</b> (bila terpaksa memakai VM 2 GB RAM, wajib menambahkan swap 2 GB dan mematikan daemon Docker setelah proses build image).</li>
  <li><b>Orkestrator &amp; Runtime:</b> Docker Engine + Docker Compose v2 plugin, K3s single-node (membundel <code>containerd</code>, <code>CoreDNS</code>, <code>Traefik</code>, <code>local-path-provisioner</code>, dan <code>metrics-server</code>), serta utilitas <code>curl</code>, <code>git</code>, dan <code>ufw</code>.</li>
  <li><b>Lingkungan Python Host:</b> Python 3.10+ dengan <code>python3-venv</code> untuk menjalankan simulator (<code>paho-mqtt==2.2.0</code>) dan utilitas ekspor CSV berbasis pustaka standar (<code>scripts/export_csv.py</code>).</li>
  <li><b>Image Kontainer Terpin:</b> <code>eclipse-mosquitto:2.0</code>, <code>influxdb:2.7</code>, <code>grafana/grafana:13.3.2</code>, dan citra lokal <code>iot-processor:v1</code> berbasis <code>python:3.11-slim</code> (<code>influxdb-client==1.50.0</code>, <code>paho-mqtt==2.2.0</code>).</li>
</ul>
""")

    sec.append(table(
        ["Komponen / Pod", "Requests / Limits YAML", "Konsumsi RAM Riil (<code>kubectl top</code>)", "Implikasi Kapasitas &amp; Catatan"],
        [
            ["<code>grafana</code> (<code>13.3.2</code>)", "Req: <code>100m / 512Mi</code><br>Lim: <code>500m / 1Gi</code>", "<code>296–359 MiB</code> aktif<br>(puncak startup <code>~752 MiB</code>)", "Menjadi alasan utama batas minimal <b>4 GB RAM</b> agar tidak <i>OOM/swap thrashing</i>."],
            ["<code>influxdb-0</code> (<code>2.7</code>)", "Req: <code>100m / 256Mi</code><br>Lim: <code>500m / 512Mi</code>", "<code>65–143 MiB</code>", "Menyimpan indeks seri TSDB dan melayani kueri Flux 6 panel serta ekspor CSV."],
            ["<code>iot-processor</code> (<code>2–6</code> Pod)", "Req: <code>50m / 64Mi</code><br>Lim: <code>200m / 128Mi</code>", "<code>35–46 MiB</code> / Pod<br>(<code>~70 MiB</code> normal; <code>~210 MiB</code> saat 6 Pod)", "Batas <code>128Mi</code> memicu <code>OOMKilled 137</code> terkendali saat <code>SIMULATE_ALLOC_MB=150</code>."],
            ["<code>mosquitto</code> (<code>2.0</code>)", "Req: <code>25m / 32Mi</code><br>Lim: <code>100m / 64Mi</code>", "<code>1–2 MiB</code>", "Sangat ringan karena <code>persistence false</code> tidak menulis antrean ke disk."]
        ],
        col_widths=["22%", "21%", "25%", "32%"],
        caption="Tabel 1. Anggaran Memori Aktual Tiap Pod dan Rasional Batas Minimum 4 GB RAM"
    ))

    # --- 3. DASAR TEORI ---
    sec.append('<h2 class="sec-head">3. DASAR TEORI</h2>')
    sec.append("""
<p class="indent">Menjalankan layanan IoT hanya dengan <code>docker run</code> atau Docker Compose tidak menyediakan mekanisme <i>control plane</i>: ketika sebuah kontainer rusak atau terhapus paksa (dengan <code>restart: "no"</code>), tidak ada pengawas yang membangunnya kembali secara otomatis, dan pembaruan konfigurasi berisiko memutus layanan. Sebaliknya, klaster Kubernetes penuh (<code>kubeadm</code> multi-node dengan <code>etcd</code> terpisah) terlalu berat untuk perangkat <i>edge</i>. <b>K3s</b> mengemas API Server, Controller Manager, Scheduler, Kubelet, dan proxy jaringan ke dalam satu biner ringan memakai penyimpanan state SQLite (melalui <i>kine</i>), <code>containerd</code> terintegrasi, <code>CoreDNS</code>, <code>Traefik</code>, <code>local-path-provisioner</code>, serta <code>metrics-server</code>.</p>

<p class="indent">Pada lapisan <i>Data Plane</i>, simulator mengirimkan JSON <code>{"sensor_id", "zone", "seq", "temp", "humidity", "timestamp"}</code> ke broker Mosquitto melalui protokol <b>MQTT v5.0</b> dengan <code>QoS=1</code> (menjamin konfirmasi <code>PUBACK</code>) dan <code>clean_start=True</code> (mencegah antrean sesi kedaluwarsa menumpuk saat nama Pod worker berganti). Agar penskalaan worker menjadi 2 hingga 6 Pod tidak menimbulkan duplikasi data, setiap Pod <code>iot-processor</code> memakai <i>client ID</i> unik <code>proc-&lt;POD_NAME&gt;</code> dan berlangganan topik <b>Shared Subscription</b> OASIS MQTT v5.0 §4.8.2: <code>$share/processor-group/datacenter/#</code>. Broker mendistribusikan setiap pesan secara bergiliran (<i>round-robin</i>) ke tepat satu worker aktif.</p>

<p class="indent">Pada penyimpanan <b>InfluxDB 2.7</b>, desain skema membedakan <b>tag</b> (diindeks untuk penyaringan/pengelompokan cepat) dan <b>field</b> (nilai numerik tanpa indeks seri global). Atribut bernilai terbatas (<code>sensor_id</code>, <code>zone</code>, <code>processed_by</code>, <code>app_version</code>, dan <code>status</code>) dijadikan <i>tag</i>, sedangkan nilai kontinu atau bertambah monotonik (<code>temperature</code>, <code>humidity</code>, <code>seq</code>, <code>client_ts_ms</code>) dijadikan <i>field</i>. Menempatkan <code>seq</code> sebagai <i>tag</i> akan memicu <i>unbounded series cardinality</i> di RAM seiring bertambahnya pesan. Visualisasi di <b>Grafana 13.3.2</b> didefinisikan deklaratif lewat <code>ConfigMap</code> (datasource Flux memakai token dari <code>Secret</code> dan 6 panel dengan rentang default <code>now-5m</code>; Panel 6 membuang kolom internal via <code>drop(columns: ["_start", "_stop", "_measurement"])</code>). Demi keamanan, InfluxDB dikunci sebagai <code>ClusterIP :8086</code> (hanya dibuka sementara lewat <code>kubectl port-forward</code> saat ekspor CSV), Mosquitto memakai <code>NodePort 31883</code> untuk klien luar klaster, dan Grafana diekspos via <code>Traefik Ingress :80</code>.</p>

<p class="indent">Pada lapisan <i>Control Plane</i>, empat mekanisme menjaga keandalan sistem: (1) <b>Cold-Start Guard</b> lewat <code>wait_for_influxdb()</code> memeriksa <code>/ping</code> tiap 2 detik sebelum worker berlangganan ke Mosquitto; (2) <b>Zero-Downtime Rolling Update</b> memadukan penanda file <code>/tmp/mqtt_ready</code> pada <code>readinessProbe</code> dengan <code>maxSurge: 1</code> dan <code>maxUnavailable: 0</code> sehingga Pod lama hanya dimatikan setelah Pod baru benar-benar siap; (3) <b>Resource Isolation</b> lewat <code>cgroups</code> batas memori <code>128Mi</code> memastikan kebocoran memori pada satu worker hanya memicu <code>OOMKilled (Exit Code 137)</code> pada Pod tersebut; dan (4) <b>Stateful Persistence</b> memadukan <code>StatefulSet</code> pada <code>influxdb-0</code> (<code>local-path</code> PVC <code>1Gi</code>) serta <code>strategy: Recreate</code> pada <code>grafana</code> agar dua Pod Grafana tidak pernah berebut mengunci berkas SQLite <code>grafana.db</code> pada volume <code>ReadWriteOnce</code> (RWO).</p>
""")

    sec.append(table(
        ["Layanan", "Variabel / Kunci", "Nilai Default (v1)", "Sumber &amp; Fungsi Kontrak"],
        [
            ["<code>iot-processor</code>", "<code>MQTT_HOST</code> / <code>MQTT_PORT</code>", "<code>mosquitto</code> / <code>1883</code>", "<code>03-processor.yaml</code>: DNS internal broker Mosquitto."],
            ["<code>iot-processor</code>", "<code>MQTT_TOPIC</code> / <code>MQTT_SHARE_GROUP</code>", "<code>datacenter/#</code> / <code>processor-group</code>", "Membentuk langganan <code>$share/processor-group/datacenter/#</code>."],
            ["<code>iot-processor</code>", "<code>TEMP_THRESHOLD</code> / <code>APP_VERSION</code>", "<code>27.0</code> / <code>v1</code> (uji v2: <code>32.0</code> / <code>v2</code>)", "Ambang evaluasi <code>ALERT</code> dan penanda versi di InfluxDB."],
            ["<code>iot-processor</code>", "<code>SIMULATE_ALLOC_MB</code> / <code>CPU_BURN_ITER</code>", "<code>0</code> / <code>0</code>", "Saklar uji <code>OOMKilled</code> (<code>150</code>) dan beban SHA-256 HPA (<code>15000</code>)."],
            ["<code>iot-processor</code>", "<code>INFLUX_URL</code> / <code>TOKEN</code> / <code>ORG</code> / <code>BUCKET</code>", "<code>http://influxdb:8086</code> + <code>Secret</code>", "Disuntikkan dari <code>influxdb-secret</code> lewat <code>secretKeyRef</code>."],
            ["<code>influxdb-0</code>", "<code>DOCKER_INFLUXDB_INIT_*</code>", "<code>setup</code>, <code>admin</code>, <code>iot-org</code>, <code>data-sensor</code>", "Inisialisasi otomatis akun, org, bucket, dan token dari <code>Secret</code>."],
            ["<code>grafana</code>", "<code>GF_SECURITY_ADMIN_*</code> &amp; Home Path", "<code>admin</code> / <code>admin123</code>; <code>iot-datacenter.json</code>", "Login dari <code>grafana-secret</code> &amp; set Home Dashboard otomatis."]
        ],
        col_widths=["16%", "27%", "25%", "32%"],
        caption="Tabel 2. Kontrak Environment Variables, Secret, dan Layanan Klaster"
    ))

    # --- 4. LANGKAH KERJA ---
    sec.append('<h2 class="sec-head">4. LANGKAH KERJA</h2>')
    sec.append(study_case_box(
        "Studi Kasus: Smart Datacenter DHT22 Monitoring &amp; Edge Orchestration",
        "Ruang server memiliki tiga zona kritis: <code>core-network</code> (<code>dht22-01</code>, suhu dasar <code>23,0°C</code>), <code>storage-area</code> (<code>dht22-02</code>, <code>25,5°C</code>), dan <code>power-ups</code> (<code>dht22-03</code>, <code>27,0°C</code>). "
        "Worker harus menandai suhu di atas <code>27,0°C</code> sebagai <code>ALERT</code>, tetap berjalan tanpa kehilangan pesan saat pembaruan versi maupun kegagalan Pod, mengisolasi Pod bermasalah, menjaga riwayat data di disk persisten, dan menambah kapasitas otomatis saat trafik melonjak. "
        "<b>Aturan eksekusi modul:</b> seluruh berkas kode dan manifest disajikan lengkap terlebih dahulu sebelum perintah dijalankan agar praktikum berjalan runtut dari awal hingga akhir tanpa macet di tengah jalan."
    ))

    sec.append(arch_svg())

    # BAGIAN A
    sec.append('<h3 class="part-head">Bagian A — Penyiapan Host Ubuntu, Direktori Proyek, Docker, dan K3s</h3>')

    sec.append("""
<div class="step-item">
  <span class="step-letter">a.</span>
  <div class="step-title">Memverifikasi Sumber Daya, Paket Dasar, dan Struktur Direktori Kerja</div>
  <p>Periksa kapasitas CPU, RAM, dan ruang disk pada host Ubuntu Server 22.04/24.04/26.04 LTS (minimal 2 vCPU, 4 GB RAM, 20 GB Disk), pasang paket dasar, lalu buat seluruh struktur direktori kerja <code>~/k3s_iot</code> beserta berkas <code>.gitignore</code>.</p>
</div>
""")
    sec.append(code_box("""# 1. Periksa sumber daya host
nproc && free -h && df -h /
# (Jika VM hanya memiliki 2 GB RAM, buat swap 2 GB terlebih dahulu):
# sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile

# 2. Pasang utilitas dasar OS (menghindari masalah PEP 668 dengan python3-venv)
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip curl git ufw ca-certificates

# 3. Buat seluruh pohon direktori proyek k3s_iot sejak awal
mkdir -p ~/k3s_iot/{esp32_simulator,processor,k3s,grafana/dashboards,docker-lab/grafana/provisioning/{datasources,dashboards},scripts,examples,exports}
cd ~/k3s_iot""", "Perintah penyiapan awal (Terminal 1):"))

    sec.append(code_box(gitignore, "Simpan ke <code>~/k3s_iot/.gitignore</code>:"))

    sec.append("""
<div class="step-item">
  <span class="step-letter">b.</span>
  <div class="step-title">Memasang Docker Engine, Compose Plugin, K3s Single-Node, dan Firewall UFW</div>
  <p>Pasang Docker Engine dan tambahkan pengguna aktif ke grup <code>docker</code>. Jalankan <code>newgrp docker</code> sebagai perintah tersendiri (karena <code>newgrp</code> membuka subshell baru; jangan digabung ke dalam satu skrip otomatis), lalu verifikasi akses Docker tanpa <code>sudo</code> sebelum memasang K3s dan UFW.</p>
</div>
""")
    sec.append(code_box("""# 1. Pasang Docker Engine + Compose plugin
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER"

# 2. Aktifkan keanggotaan grup docker pada shell saat ini (jalankan terpisah)
newgrp docker
docker --version && docker compose version && docker ps

# 3. Pasang K3s single-node (izin baca kubeconfig) dan atur ~/.kube/config
curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--write-kubeconfig-mode 644" sh -
mkdir -p ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown "$(id -u):$(id -g)" ~/.kube/config
chmod 600 ~/.kube/config
echo 'export KUBECONFIG=~/.kube/config' >> ~/.bashrc
export KUBECONFIG=~/.kube/config

# 4. Pastikan node Ready dan seluruh pod kube-system (coredns, traefik, metrics-server) aktif
kubectl get nodes
kubectl get pods -n kube-system

# 5. Konfigurasi firewall UFW (izinkan SSH 22/tcp dulu sebelum enable --force)
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 31883/tcp
sudo ufw --force enable
sudo ufw status""", "Perintah instalasi Docker, K3s, dan UFW (Terminal 1):"))

    # BAGIAN B
    sec.append('<h3 class="part-head">Bagian B — Implementasi Simulator, Worker Processor, dan Utilitas</h3>')
    sec.append("<p><i>Catatan penyusunan berkas:</i> seluruh kode pada Bagian B hingga Bagian D dibuat terlebih dahulu di dalam <code>~/k3s_iot/</code> (menggunakan editor teks seperti <code>nano</code> atau blok <code>cat &lt;&lt;'EOF' &gt; path/berkas</code>) sebelum dieksekusi.</p>")

    sec.append("""
<div class="step-item">
  <span class="step-letter">c.</span>
  <div class="step-title">Menyajikan Kode Simulator DHT22 dan Menyiapkan Virtual Environment</div>
  <p>Simulator mengirimkan payload JSON terstruktur dengan nomor urut <code>seq</code> monotonik dan stempel waktu 13-digit milidetik melalui MQTT v5.0 (<code>QoS=1</code>, <code>clean_start=True</code>). Sajikan kedua berkas simulator di bawah ini terlebih dahulu, baru buat lingkungan virtual Python dan uji opsi CLI-nya.</p>
</div>
""")
    sec.append(code_box(sim_req, "Berkas <code>esp32_simulator/requirements.txt</code>:"))
    sec.append(code_box(sim_py, "Berkas <code>esp32_simulator/main.py</code>:", long=True))
    sec.append(code_box("""cd ~/k3s_iot
python3 -m venv esp32_simulator/.venv
./esp32_simulator/.venv/bin/pip install --upgrade pip
./esp32_simulator/.venv/bin/pip install -r esp32_simulator/requirements.txt
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --help""", "Jalankan setelah kode simulator tersimpan:"))

    sec.append("""
<div class="step-item">
  <span class="step-letter">d.</span>
  <div class="step-title">Menyajikan Kode Worker Processor dan Skrip Utilitas</div>
  <p>Worker <code>processor/processor.py</code> memastikan kesiapan InfluxDB via <code>wait_for_influxdb()</code> (<code>/ping</code> tiap 2 detik) sebelum menyentuh broker Mosquitto, mengatur file kesiapan <code>/tmp/mqtt_ready</code>, dan mendukung parameter uji <code>SIMULATE_ALLOC_MB</code> serta <code>CPU_BURN_ITER</code>. Skrip <code>build_and_import.sh</code> mengemas image ke <code>/tmp</code> dan menghapus arsip <code>.tar</code> otomatis lewat <code>trap cleanup EXIT</code>, sedangkan <code>export_csv.py</code> mengekspor pengukuran <code>server_room</code> ke CSV 9 kolom.</p>
</div>
""")
    sec.append(code_box(proc_req, "Berkas <code>processor/requirements.txt</code>:"))
    sec.append(code_box(proc_df, "Berkas <code>processor/Dockerfile</code>:"))
    sec.append(code_box(proc_py, "Berkas <code>processor/processor.py</code>:", long=True))
    sec.append(code_box(build_sh, "Berkas <code>scripts/build_and_import.sh</code>:"))
    sec.append(code_box(export_py, "Berkas <code>scripts/export_csv.py</code>:", long=True))
    sec.append(code_box("""cd ~/k3s_iot
chmod +x scripts/build_and_import.sh
python3 scripts/export_csv.py --help""", "Aktifkan izin eksekusi skrip dan verifikasi CLI ekspor CSV:"))

    # BAGIAN C
    sec.append('<h3 class="part-head">Bagian C — Dashboard Grafana dan Lab Pembanding Docker Compose</h3>')

    sec.append("""
<div class="step-item">
  <span class="step-letter">e.</span>
  <div class="step-title">Menyajikan Konfigurasi Dashboard Grafana dan Stack <code>docker-lab/</code></div>
  <p>Sebelum menjalankan Docker Compose pembanding, seluruh berkas konfigurasi yang di-mount oleh container (<code>iot-datacenter.json</code>, <code>mosquitto.conf</code>, <code>datasource.yaml</code>, <code>dashboards.yaml</code>, dan <code>docker-compose.yml</code>) wajib dibuat lengkap terlebih dahulu agar Docker tidak membuat direktori kosong pengganti berkas konfigurasi.</p>
</div>
""")
    sec.append(code_box(dash_json, "Berkas <code>grafana/dashboards/iot-datacenter.json</code>:", long=True))
    sec.append(code_box(mosq_conf, "Berkas <code>docker-lab/mosquitto.conf</code>:"))
    sec.append(code_box(ds_yaml, "Berkas <code>docker-lab/grafana/provisioning/datasources/datasource.yaml</code>:"))
    sec.append(code_box(db_yaml, "Berkas <code>docker-lab/grafana/provisioning/dashboards/dashboards.yaml</code>:"))
    sec.append(code_box(dc_yaml, "Berkas <code>docker-lab/docker-compose.yml</code>:", long=True))

    sec.append("""
<div class="step-item">
  <span class="step-letter">f.</span>
  <div class="step-title">Menjalankan Lab Pembanding Docker Compose dan Menguji Ketiadaan <i>Self-Healing</i></div>
  <p>Nyalakan stack <code>docker-lab/</code> dengan kebijakan <code>restart: "no"</code>. Tunggu log <code>processor</code> hingga InfluxDB siap, kirim 3 siklus data ke port <code>1883</code>, buktikan hasil ekspor CSV, lalu hapus paksa kontainer worker untuk membuktikan bahwa kontainer non-orkestrasi tidak pulih otomatis. Setelah selesai, jalankan <code>down -v</code> agar port <code>1883</code>, <code>8086</code>, dan <code>3000</code> kembali bebas (jangan matikan daemon Docker sebelum Bagian D selesai melakukan build image).</p>
</div>
""")
    sec.append(code_box("""# 1. Nyalakan stack Docker Lab (pakai GRAFANA_PORT=3003 bila port 3000 sedang terpakai)
cd ~/k3s_iot/docker-lab
docker compose up -d --build
docker compose ps

# 2. Tunggu InfluxDB siap & worker terhubung ke Mosquitto (tekan Ctrl+C setelah baris 'Terhubung ke mosquitto:1883' muncul)
docker compose logs -f processor

# 3. Kirim 3 siklus data uji (9 pesan) ke port MQTT Docker (1883) dan verifikasi lewat ekspor CSV
cd ~/k3s_iot
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --port 1883 --interval 0.5 --count 3
sleep 2
python3 scripts/export_csv.py --start -5m --output /tmp/docker_lab_test.csv
cat /tmp/docker_lab_test.csv

# 4. Uji pembanding tanpa orchestrator: hapus paksa worker dan amati tidak ada pemulihan otomatis
docker rm -f "$(docker compose -f docker-lab/docker-compose.yml ps -q processor)"
docker compose -f docker-lab/docker-compose.yml ps -a
# Pengamatan: kontainer processor hilang permanen (0 replika aktif) dan pesan baru tidak akan diproses.

# 5. Pembersihan wajib sebelum beralih ke K3s (membebaskan port 1883, 8086, 3000 dan volume uji)
docker compose -f docker-lab/docker-compose.yml down -v
docker ps -a""", "Prosedur eksekusi Lab Pembanding Docker Compose:"))

    # BAGIAN D
    sec.append('<h3 class="part-head">Bagian D — Build Image, Manifest Deklaratif K3s, dan Clean Apply</h3>')

    sec.append("""
<div class="step-item">
  <span class="step-letter">g.</span>
  <div class="step-title">Membangun dan Mengimpor Image <code>iot-processor:v1</code> ke <code>containerd</code> K3s</div>
  <p>Bangun citra <code>iot-processor:v1</code> dari direktori <code>processor/</code> lalu impor ke runtime <code>containerd</code> milik K3s menggunakan skrip <code>scripts/build_and_import.sh</code> yang telah disiapkan pada Bagian B. Karena <code>03-processor.yaml</code> memakai <code>imagePullPolicy: Never</code>, langkah ini wajib berhasil sebelum manifest K3s diterapkan.</p>
</div>
""")
    sec.append(code_box("""cd ~/k3s_iot
sudo systemctl start k3s
./scripts/build_and_import.sh

# (Opsional khusus VM ber-RAM <= 4 GB): matikan daemon Docker SETELAH impor image selesai agar RAM hemat
# sudo systemctl disable --now docker docker.socket containerd""", "Build dan impor image lokal ke K3s:"))

    sec.append("""
<div class="step-item">
  <span class="step-letter">h.</span>
  <div class="step-title">Menyajikan Seluruh Manifest Deklaratif K3s (<code>00</code> s.d. <code>05</code>)</div>
  <p>Sajikan seluruh enam berkas manifest di bawah folder <code>k3s/</code> secara lengkap sebelum menerapkan klaster: pemisahan kredensial (<code>00-secrets.yaml</code>), broker Mosquitto (<code>01-mosquitto.yaml</code>), TSDB InfluxDB StatefulSet (<code>02-influxdb.yaml</code>), pool worker dengan <i>readinessProbe</i> (<code>03-processor.yaml</code>), Grafana persistent + provisioning 6 panel (<code>04-grafana.yaml</code>), serta HorizontalPodAutoscaler (<code>05-processor-hpa.yaml</code>).</p>
</div>
""")
    sec.append(code_box(sec_yaml, "Berkas <code>k3s/00-secrets.yaml</code>:"))
    sec.append(code_box(mosq_yaml, "Berkas <code>k3s/01-mosquitto.yaml</code>:", long=True))
    sec.append(code_box(inf_yaml, "Berkas <code>k3s/02-influxdb.yaml</code>:", long=True))
    sec.append(code_box(proc_yaml, "Berkas <code>k3s/03-processor.yaml</code>:", long=True))
    sec.append(code_box(graf_yaml, "Berkas <code>k3s/04-grafana.yaml</code>:", long=True))
    sec.append(code_box(hpa_yaml, "Berkas <code>k3s/05-processor-hpa.yaml</code>:"))

    sec.append("""
<div class="step-item">
  <span class="step-letter">i.</span>
  <div class="step-title">Menerapkan Manifest (<i>Clean Apply</i>) dan Memverifikasi Kesiapan Klaster</div>
  <p>Terapkan seluruh folder <code>k3s/</code> secara berurutan (<code>00</code> hingga <code>05</code>). Gunakan batas waktu <code>300s</code> agar proses penarikan image publik pertama kali tidak mengalami <i>timeout</i>. Periksa log worker untuk memastikan mekanisme <i>cold-start guard</i> <code>wait_for_influxdb()</code> berjalan sukses, dan pastikan <code>metrics-server</code> sudah melaporkan metrik CPU/RAM.</p>
</div>
""")
    sec.append(code_box("""cd ~/k3s_iot
kubectl apply -f k3s/
kubectl rollout status sts/influxdb --timeout=300s
kubectl rollout status deploy/mosquitto deploy/iot-processor deploy/grafana --timeout=300s
kubectl get deploy,sts,pods,svc,pvc,hpa,ingress

# Verifikasi cold-start guard & metrics-server (tunggu ~20s bila HPA masih menampilkan <unknown>)
kubectl logs -l app=iot-processor --tail=20
kubectl top nodes && kubectl top pods""", "Penerapan manifest dan verifikasi klaster K3s:"))

    sec.append(code_box("""# Keluaran referensi log startup worker (cold-start guard):
[iot-processor-7c7c6fdb68-gnj8h][v1] Menunggu InfluxDB http://influxdb:8086 siap...
[iot-processor-7c7c6fdb68-gnj8h][v1] InfluxDB siap di http://influxdb:8086 (/ping OK).
[iot-processor-7c7c6fdb68-gnj8h][v1] Terhubung ke mosquitto:1883 | Subscribe=$share/processor-group/datacenter/# | Threshold=27.0°C""", "Referensi keluaran log cold-start worker:"))

    # BAGIAN E
    sec.append('<h3 class="part-head">Bagian E — Pengujian Lengkap 7 Skenario Klaster K3s dan Ekspor CSV</h3>')
    sec.append("<p>Jalankan tujuh skenario berikut secara berurutan dan catat seluruh angka terukur pada <b>Tabel 3</b> di akhir Bagian E. Perhatikan pemisahan <b>Terminal 1</b> dan <b>Terminal 2</b> pada skenario yang memerlukan pantauan <i>watch</i> (<code>-w</code>) atau aliran data kontinu.</p>")

    # Skenario 1
    sec.append("""
<div class="step-item">
  <span class="step-letter">j.</span>
  <div class="step-title">Skenario 1 — Pipeline <i>End-to-End</i>, Klasifikasi Suhu, &amp; Validasi 6 Panel Grafana</div>
  <p><b>Yang diuji:</b> Keterhubungan penuh <code>esp32_simulator</code> &rarr; Mosquitto (<code>31883</code>) &rarr; <code>iot-processor</code> &rarr; InfluxDB &rarr; Grafana, akurasi ambang <code>27,0°C</code> (<code>NORMAL</code> vs <code>ALERT</code>), serta tampilan Panel 6 bebas kolom internal pada rentang default <code>now-5m</code>.</p>
</div>
""")
    sec.append(code_box("""cd ~/k3s_iot
# 1. Kirim 2 siklus normal (6 pesan) dan 2 siklus overheat deterministik 31.5 C (6 pesan)
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --interval 0.5 --count 2
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --temp 31.5 --interval 0.5 --count 2
sleep 2
kubectl logs -l app=iot-processor --tail=20

# 2. Verifikasi Grafana via curl (atau buka http://localhost / http://<IP-VM> login admin/admin123)
curl -s -o /dev/null -w "Grafana health HTTP %{http_code}\\n" http://localhost/api/health
curl -s -u admin:admin123 http://localhost/api/dashboards/uid/iot-datacenter | head -c 180; echo ""

# 3. Verifikasi data di InfluxDB via port-forward sementara lalu tutup kembali
kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
PF_PID=$!
sleep 2
python3 scripts/export_csv.py --start -10m --output /tmp/uji1.csv
kill $PF_PID
cat /tmp/uji1.csv""", "Perintah uji Skenario 1:"))

    # Skenario 2
    sec.append("""
<div class="step-item">
  <span class="step-letter">k.</span>
  <div class="step-title">Skenario 2 — <i>Self-Healing</i> (<i>Reconciliation Loop</i>) vs. Lab Docker</div>
  <p><b>Yang diuji:</b> Kemampuan <code>ReplicaSet Controller</code> K3s mendeteksi penghapusan paksa salah satu Pod worker dan menyalakan Pod pengganti hingga lolos <code>readinessProbe</code> <code>/tmp/mqtt_ready</code> secara otomatis (acuan <code>ganen-vm</code>: pulih <code>2/2 Ready</code> dalam <code>3,31 detik</code>).</p>
</div>
""")
    sec.append(code_box("""# Terminal 1 (pantau waktu pemulihan real-time; tekan Ctrl+C setelah 2/2 Running & Ready):
kubectl get pods -l app=iot-processor -w

# Terminal 2 (hapus paksa satu Pod worker):
kubectl delete pod "$(kubectl get pods -l app=iot-processor -o jsonpath='{.items[0].metadata.name}')" """, "Perintah uji Skenario 2 (dua terminal):"))

    # Skenario 3
    sec.append("""
<div class="step-item">
  <span class="step-letter">l.</span>
  <div class="step-title">Skenario 3 — <i>Horizontal Scaling</i> &amp; MQTT v5.0 <i>Shared Subscription</i> (Nol Duplikasi)</div>
  <p><b>Yang diuji:</b> Penskalaan worker ke 3 replika tidak menduplikasi penulisan data berkat <code>$share/processor-group/datacenter/#</code>. Penanda waktu <code>T_START</code> mengisolasi tepat 30 pesan uji (<code>seq 1..30</code>) agar verifikasi keunikan dan sebaran beban per Pod presisi.</p>
</div>
""")
    sec.append(code_box("""cd ~/k3s_iot
kubectl scale deploy/iot-processor --replicas=3
kubectl rollout status deploy/iot-processor --timeout=120s

sleep 1 && T_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --interval 0.1 --count 10
sleep 2

kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
PF_PID=$!
sleep 2
python3 scripts/export_csv.py --start "$T_START" --output /tmp/uji3.csv
kill $PF_PID

python3 -c '
import csv, collections
rows = list(csv.DictReader(open("/tmp/uji3.csv")))
seqs = [int(r["seq"]) for r in rows]
print("Baris:", len(rows), "| Unik seq:", len(set(seqs)), "| Min..Max:", min(seqs), "..", max(seqs))
print("Sebaran processed_by:", dict(collections.Counter(r["processed_by"] for r in rows)))
'
# Acuan hasil: Baris: 30 | Unik seq: 30 | Min..Max: 1 .. 30 | sebaran merata (mis. 10 / 10 / 10)

# Kembalikan ke 2 replika sebelum Skenario 4
kubectl scale deploy/iot-processor --replicas=2
kubectl rollout status deploy/iot-processor --timeout=120s""", "Perintah uji dan verifikasi kuantitatif Skenario 3:"))

    # Skenario 4
    sec.append("""
<div class="step-item">
  <span class="step-letter">m.</span>
  <div class="step-title">Skenario 4 — <i>Resource Isolation</i> (<code>cgroups</code> Limit <code>128Mi</code> &amp; <code>OOMKilled 137</code>)</div>
  <p><b>Yang diuji:</b> Kernel Linux menghentikan Pod baru yang mengalokasikan <code>150 MiB</code> melampaui batas <code>128Mi</code> dengan alasan <code>OOMKilled (Exit Code 137)</code>, sementara dua Pod lama yang sehat, <code>mosquitto</code>, <code>influxdb-0</code>, dan <code>grafana</code> tetap <code>1/1 Running</code> dengan <code>RESTARTS: 0</code>.</p>
</div>
""")
    sec.append(code_box("""kubectl set env deploy/iot-processor SIMULATE_ALLOC_MB=150
# Pantau selama ~10-15 detik hingga terlihat status OOMKilled / CrashLoopBackOff, lalu tekan Ctrl+C:
kubectl get pods -l app=iot-processor -w

# Periksa detail terminasi kernel dan pastikan Pod lain tetap 0 restarts:
kubectl get pods
kubectl describe pod -l app=iot-processor | grep -B 2 -A 8 -E "OOMKilled|Last State"

# Pulihkan deployment kembali sehat (2/2 Running):
kubectl set env deploy/iot-processor SIMULATE_ALLOC_MB=0
kubectl rollout status deploy/iot-processor --timeout=120s
kubectl get pods""", "Perintah uji Skenario 4:"))

    # Skenario 5
    sec.append("""
<div class="step-item">
  <span class="step-letter">n.</span>
  <div class="step-title">Skenario 5 — <i>Rolling Update &amp; Rollback Zero-Downtime</i> (<code>v1 &rarr; v2 &rarr; v1</code>)</div>
  <p><b>Yang diuji:</b> Perubahan ambang suhu dari <code>27,0°C</code> (<code>v1</code>) ke <code>32,0°C</code> (<code>v2</code>) lalu <i>rollback</i> ke <code>v1</code> saat aliran konstan suhu <code>29,0°C</code> berjalan pada <code>dht22-01</code>. Status harus berubah dari <code>ALERT</code> &rarr; <code>NORMAL</code> &rarr; <code>ALERT</code> dengan 0 pesan hilang (<i>gapless</i> <code>seq</code>).</p>
</div>
""")
    sec.append(code_box("""# Terminal 1: catat T_START lalu kirim suhu konstan 29.0 C tiap 0.5 detik (biarkan berjalan selama update & rollback)
cd ~/k3s_iot
sleep 1 && T_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --temp 29.0 --interval 0.5 --sensor dht22-01

# Terminal 2: lakukan update ke v2, tunggu rollout selesai, lalu rollback ke v1
kubectl set env deploy/iot-processor TEMP_THRESHOLD=32.0 APP_VERSION=v2
kubectl rollout status deploy/iot-processor --timeout=120s
sleep 5
kubectl rollout history deploy/iot-processor
kubectl rollout undo deploy/iot-processor
kubectl rollout status deploy/iot-processor --timeout=120s

# Kembali ke Terminal 1: tekan Ctrl+C untuk menghentikan simulator, lalu verifikasi kelengkapan seq:
kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
PF_PID=$!
sleep 2
python3 scripts/export_csv.py --start "$T_START" --output /tmp/uji5.csv
kill $PF_PID

python3 -c '
import csv, collections
rows = [r for r in csv.DictReader(open("/tmp/uji5.csv")) if r["sensor_id"] == "dht22-01"]
seqs = sorted(int(r["seq"]) for r in rows)
gapless = bool(seqs) and (seqs == list(range(1, len(seqs) + 1)))
print("Total:", len(rows), "| Gapless:", gapless,
      "| Distribusi (app_version, status):", dict(collections.Counter((r["app_version"], r["status"]) for r in rows)))
'
# Acuan hasil (ganen-vm): Total=42 | Gapless=True | {("v1","ALERT"): 24, ("v2","NORMAL"): 18}""", "Perintah uji Skenario 5:"))

    # Skenario 6
    sec.append("""
<div class="step-item">
  <span class="step-letter">o.</span>
  <div class="step-title">Skenario 6 — Persistensi <i>Stateful</i> (<code>PVC + Recreate</code>) &amp; <i>Cold-Start</i> <code>wait_for_influxdb()</code></div>
  <p><b>Yang diuji:</b> Penghapusan paksa Pod <code>influxdb-0</code>, <code>grafana</code>, dan satu worker bersamaan tidak menghilangkan baris data pada <code>influxdb-data</code> maupun provisioning Grafana, sementara worker pengganti otomatis menunggu <code>/ping OK</code> sebelum berlangganan MQTT.</p>
</div>
""")
    sec.append(code_box("""cd ~/k3s_iot
# 1. Hitung jumlah baris sebelum penghapusan Pod (tutup port-forward sebelum menghapus influxdb-0)
kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
PF_PID=$!
sleep 2
python3 scripts/export_csv.py --start 0 --output /tmp/pre_s6.csv
kill $PF_PID

# 2. Hapus influxdb-0, grafana, dan satu worker bersamaan, lalu tunggu pemulihan penuh
kubectl delete pod influxdb-0 \\
  "$(kubectl get pod -l app=grafana -o jsonpath='{.items[0].metadata.name}')" \\
  "$(kubectl get pod -l app=iot-processor -o jsonpath='{.items[0].metadata.name}')"
kubectl rollout status sts/influxdb deploy/grafana deploy/iot-processor --timeout=180s

# 3. Verifikasi log cold-start worker baru, status PVC Bound, dan hitung ulang baris pasca-pemulihan
kubectl logs -l app=iot-processor --tail=20
kubectl get pvc,pods
kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
PF_PID=$!
sleep 2
python3 scripts/export_csv.py --start 0 --output /tmp/post_s6.csv
kill $PF_PID
wc -l /tmp/pre_s6.csv /tmp/post_s6.csv
# Acuan hasil (ganen-vm): pulih 16,25 detik; jumlah baris sebelum dan sesudah identik (0 data hilang).""", "Perintah uji Skenario 6:"))

    # Skenario 7
    sec.append("""
<div class="step-item">
  <span class="step-letter">p.</span>
  <div class="step-title">Skenario 7 — <i>Autoscaling</i> Otomatis (<code>HPA + Flood Mode</code>) &amp; Ekspor CSV Final</div>
  <p><b>Yang diuji:</b> <code>HorizontalPodAutoscaler</code> menaikkan jumlah worker dari <code>2</code> hingga puncak <code>6</code> replika saat beban CPU melewati target <code>50%</code>, menurunkannya kembali ke <code>2</code> setelah beban reda (<code>stabilizationWindowSeconds: 30</code>), lalu mengekspor seluruh isi bucket ke <code>exports/sensor_data.csv</code>.</p>
</div>
""")
    sec.append(code_box("""cd ~/k3s_iot
# 1. Aktifkan beban komputasi SHA-256 per pesan dan pastikan HPA menampilkan persentase CPU (bukan <unknown>)
kubectl set env deploy/iot-processor CPU_BURN_ITER=15000
kubectl rollout status deploy/iot-processor --timeout=120s
kubectl get hpa iot-processor-hpa

# 2. Jalankan 2 instans simulator mode flood (log diarahkan ke /tmp agar tidak mengganggu tampilan watch)
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --mode flood --client-id flood-1 > /tmp/flood1.log 2>&1 &
F1=$!
./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --mode flood --client-id flood-2 > /tmp/flood2.log 2>&1 &
F2=$!

# Pantau scale-up 2 -> 6 Pod (~60-90 detik; tekan Ctrl+C setelah REPLICAS mencapai 6):
kubectl get hpa iot-processor-hpa -w

# 3. Hentikan kedua simulator flood secara bersih, reset CPU_BURN_ITER=0, lalu amati scale-down kembali ke 2:
kill $F1 $F2
kubectl set env deploy/iot-processor CPU_BURN_ITER=0
kubectl rollout status deploy/iot-processor --timeout=120s
kubectl get hpa iot-processor-hpa -w
# (Tekan Ctrl+C setelah REPLICAS kembali ke 2; acuan ganen-vm: puncak CPU 400%/50% -> 6 Pod -> tenang 12%/50% 2 Pod)

# 4. Ekspor final seluruh bucket ke exports/sensor_data.csv via port-forward
kubectl port-forward svc/influxdb 8086:8086 > /tmp/pf_influx.log 2>&1 &
PF_PID=$!
sleep 2
python3 scripts/export_csv.py --start 0 --output exports/sensor_data.csv
kill $PF_PID
head -n 10 exports/sensor_data.csv
wc -l exports/sensor_data.csv""", "Perintah uji Skenario 7 dan ekspor CSV akhir:"))

    sec.append(table(
        ["Sesi / Skenario", "Aksi Kunci", "Hasil Pengamatan Terukur (Diisi Praktikan)", "Bukti"],
        [
            ["Bagian C — Docker Lab", "<code>docker rm -f ...</code>", "Status worker pasca-hapus: <code>_______</code> | Pulih otomatis? <code>(Ya/Tidak)</code>", "Screenshot <code>ps -a</code>"],
            ["Uji 1 — End-to-End", "<code>--temp 31.5 --count 2</code>", "Baris CSV <code>uji1</code>: <code>____</code> | Panel Grafana <code>200</code>: <code>(__/6)</code>", "Screenshot Grafana"],
            ["Uji 2 — Self-Healing", "<code>kubectl delete pod &lt;pod&gt;</code>", "Pod lama/baru: <code>______ / ______</code> | Waktu pulih: <code>____ dtk</code>", "Screenshot <code>pods -w</code>"],
            ["Uji 3 — Shared Sub", "<code>scale=3</code> + <code>--count 10</code>", "Baris/Unik: <code>___/30</code> | Sebaran 3 Pod: <code>__ / __ / __</code>", "Screenshot Panel 5"],
            ["Uji 4 — OOMKilled", "<code>SIMULATE_ALLOC_MB=150</code>", "Reason: <code>_______</code> | Exit Code: <code>___</code> | Restarts DB/Grafana: <code>___</code>", "Screenshot <code>describe</code>"],
            ["Uji 5 — Rolling Update", "<code>v1 &rarr; v2(32.0) &rarr; undo</code>", "Total/Gapless: <code>___ / (Ya/Tidak)</code> | Distribusi v1/v2: <code>____</code>", "Screenshot Panel 6"],
            ["Uji 6 — PVC Persistence", "<code>delete influxdb-0 &lt;graf&gt;</code>", "Waktu pulih: <code>____ dtk</code> | Baris pra vs pasca: <code>____ vs ____</code>", "Screenshot <code>get pvc</code>"],
            ["Uji 7 — HPA Flood + CSV", "<code>CPU_BURN_ITER=15000</code>", "CPU puncak: <code>___%/50%</code> | Replika maks/akhir: <code>__ / __</code> | Total CSV: <code>____</code>", "Screenshot <code>get hpa</code>"]
        ],
        col_widths=["20%", "23%", "41%", "16%"],
        caption="Tabel 3. Lembar Pengamatan Mahasiswa (Diisi Saat Praktikum)"
    ))

    sec.append(table(
        ["Gejala / Error", "Penyebab Teknis", "Solusi Pemulihan Cepat"],
        [
            ["Grafana <code>502 Bad Gateway</code> atau <code>kubectl top</code> <code>401 Unauthorized</code>", "Pergeseran jam VM pasca <i>suspend</i> (<code>service account token is not valid yet</code>).", "<code>kubectl delete pod -n kube-system -l app.kubernetes.io/name=traefik</code><br><code>kubectl delete pod -n kube-system -l k8s-app=metrics-server</code>"],
            ["<code>spec.strategy.rollingUpdate: Forbidden</code> saat <code>kubectl apply</code>", "Mengubah strategi Deployment dari <code>RollingUpdate</code> ke <code>Recreate</code> menyisakan field lama.", "Hapus objek Deployment lama (<code>kubectl delete deploy grafana</code>) lalu <code>kubectl apply -f k3s/04-grafana.yaml</code>."],
            ["Status PVC tertahan di <code>Pending</code> sebelum Pod berjalan", "StorageClass <code>local-path</code> memakai mode <code>WaitForFirstConsumer</code>.", "Normal. PVC otomatis berubah ke <code>Bound</code> saat Pod penggunanya dijadwalkan."],
            ["<code>port-forward</code> putus atau bentrok di port <code>8086</code> / <code>3000</code>", "Stack <code>docker-lab</code> masih berjalan atau Pod <code>influxdb-0</code> baru dihapus (Skenario 6).", "Pastikan <code>docker compose down -v</code> sudah dijalankan, dan nyalakan ulang <code>kubectl port-forward svc/influxdb 8086:8086</code>."]
        ],
        col_widths=["26%", "32%", "42%"],
        caption="Tabel 4. Matriks Troubleshooting Cepat Klaster K3s"
    ))

    # --- 5. TUGAS ---
    sec.append('<h2 class="sec-head">5. TUGAS</h2>')
    sec.append(study_case_box(
        "Studi Kasus Tugas: Ekspansi Sensor Zona ke-4 dan Analisis Arsitektur Edge",
        "Pengelola pusat data menambah rak baterai cadangan pada zona <code>backup-cooling</code> dengan sensor baru <code>dht22-04</code> (suhu dasar <code>24,5°C</code>, kelembapan dasar <code>46,0%</code>). "
        "Anda diminta memperluas sistem agar mendukung sensor keempat, menguji integritas datanya melalui pipeline K3s, serta menganalisis enam pertanyaan arsitektural di bawah ini."
    ))
    sec.append("""
<ol class="num refs">
  <li><b>Ekspansi Simulator &amp; Uji Pipeline:</b> Tambahkan <code>dht22-04</code> (<code>backup-cooling</code>) pada <code>DEFAULT_SENSORS</code> serta opsi <code>--sensor</code> di <code>esp32_simulator/main.py</code>, kirim minimal <code>20</code> siklus data campuran normal dan overheat (<code>--temp 30.5</code>), lalu buktikan keempat zona tampil pada Grafana dan terekspor rapi ke berkas <code>exports/tugas_4zona.csv</code> via <code>scripts/export_csv.py</code>.</li>
  <li style="break-inside: avoid;"><b>Analisis Konseptual (Wajib Dijawab Tertulis):</b>
    <ul class="disc">
      <li><b>Kardinalitas InfluxDB:</b> Mengapa <code>sensor_id</code>, <code>zone</code>, dan <code>processed_by</code> dijadikan <i>tag</i> sedangkan <code>seq</code> dijadikan <i>field</i>? Jelaskan dampaknya terhadap memori jika <code>seq</code> dijadikan <i>tag</i>.</li>
      <li><b>Strategi <code>Recreate</code> pada RWO PVC:</b> Mengapa <code>k3s/04-grafana.yaml</code> wajib memakai <code>Recreate</code> alih-alih <code>RollingUpdate</code> ketika terpasang ke <code>grafana-pvc</code> (<code>ReadWriteOnce</code>)?</li>
      <li><b>Isolasi Layanan:</b> Jelaskan alasan keamanan di balik penggunaan <code>ClusterIP :8086</code> untuk InfluxDB, <code>NodePort 31883</code> untuk Mosquitto, dan <code>Ingress :80</code> untuk Grafana.</li>
      <li><b>Interaksi Startup &amp; Zero-Downtime:</b> Jelaskan bagaimana <code>wait_for_influxdb()</code>, penanda <code>/tmp/mqtt_ready</code> pada <code>readinessProbe</code>, dan <code>maxUnavailable: 0</code> bekerja bersama mencegah kehilangan pesan.</li>
      <li><b>Protokol MQTT v5.0:</b> Mengapa topik <code>$share/processor-group/datacenter/#</code> pada Mosquitto 2.0 mensyaratkan <code>protocol=mqtt.MQTTv5</code> dan <code>clean_start=True</code>?</li>
      <li><b>Komparasi Orkestrator:</b> Bandingkan mekanisme kegagalan pada <code>docker rm -f</code> (Bagian C) terhadap <i>reconciliation loop</i> K3s saat <code>kubectl delete pod</code> (Skenario 2).</li>
    </ul>
  </li>
</ol>
<p><b>Ketentuan pengumpulan tugas:</b></p>
<ul class="disc">
  <li>Berkas <code>esp32_simulator/main.py</code> hasil modifikasi dan cuplikan 20 baris <code>exports/tugas_4zona.csv</code>.</li>
  <li>Tabel 3 (Lembar Pengamatan Mahasiswa) yang telah terisi lengkap beserta tangkapan layar bukti 7 skenario uji.</li>
  <li>Laporan singkat (maksimal 3 halaman) berisi jawaban enam pertanyaan analisis konseptual serta kesiapan demo lisan 8–10 menit.</li>
</ul>
""")

    sec.append(table(
        ["Kriteria Penilaian", "Bobot", "Indikator Skor Maksimal (85–100% dari Bobot)"],
        [
            ["1. Setup Host, Build Image, &amp; Docker Lab", "<b>15%</b>", "<code>.venv</code>, <code>build_and_import.sh</code>, dan <code>docker-lab/</code> berjalan bersih; bukti gagal permanen <code class=\"nw\">docker rm -f</code> lengkap dan stack dibersihkan (<code class=\"nw\">down -v</code>)."],
            ["2. Pipeline End-to-End, Grafana, &amp; Ekspor CSV", "<b>20%</b>", "Seluruh 6 panel Grafana aktif (HTTP 200, <code>now-5m</code>, Panel 6 bersih), klasifikasi <code>NORMAL/ALERT</code> tepat, dan <code>export_csv.py</code> valid."],
            ["3. Uji Control Plane (Skenario 2, 3, 4, &amp; 5)", "<b>35%</b>", "<i>Self-Healing</i>, <i>Shared Sub</i> 30/30 unik, <code>OOMKilled 137</code> terisolasi, serta <i>Rolling Update/Rollback</i> tanpa celah <code>seq</code> terukur kuantitatif."],
            ["4. Persistensi Stateful (PVC) &amp; Autoscaling (HPA)", "<b>20%</b>", "<code>influxdb-0</code> &amp; <code>grafana</code> pulih dengan 0 kehilangan data (Skenario 6) dan HPA terbukti scale-up ke 6 Pod lalu kembali ke 2 (Skenario 7)."],
            ["5. Tugas Ekspansi, Worksheet, &amp; Demo Lisan", "<b>10%</b>", "Tugas <code>dht22-04</code>, Tabel 3, dan 6 jawaban konseptual lengkap serta demo lisan terstruktur (8–10 menit)."]
        ],
        col_widths=["29%", "8%", "63%"],
        caption="Tabel 5. Rubrik Penilaian Praktikum (Total 100%)"
    ))

    # --- 6. REFERENSI ---
    sec.append('<h2 class="sec-head">6. REFERENSI</h2>')
    sec.append("""
<ol class="num refs">
  <li>Čilić, I., Krivić, P., Podnar Žarko, I., &amp; Kušek, M. (2023). <i>Performance Evaluation of Container Orchestration Tools in Edge Computing Environments</i>. MDPI Sensors, 23(8), 4008. DOI: <code>10.3390/s23084008</code>.</li>
  <li>Yakubov, D., &amp; Hästbacka, D. (2025). <i>Comparative Analysis of Lightweight Kubernetes Distributions for Edge Computing: Performance and Resource Efficiency</i>. Springer LNCS vol. 15547 / arXiv:2504.03656.</li>
  <li>Skoularikis, M., et al. (2025). <i>Kubernetes in Edge and Cloud Computing: A Comparative Study of K3s, K0s, MicroK8s, and K8s</i>. EEITE 2025. DOI: <code>10.13140/RG.2.2.19852.22403</code>.</li>
  <li>SUSE / Rancher Labs. <i>K3s Lightweight Kubernetes — Architecture, Installation, &amp; Local Path Provisioner</i>. <code>https://docs.k3s.io/</code></li>
  <li>Kubernetes Documentation. <i>Deployments, StatefulSets, Container Probes, PersistentVolumes, &amp; HPA (autoscaling/v2)</i>. <code>https://kubernetes.io/docs/</code></li>
  <li>OASIS Standard (2019). <i>MQTT Version 5.0 — Section 4.8.2 Shared Subscriptions</i>. <code>https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html</code></li>
  <li>InfluxData Documentation. <i>InfluxDB 2.7, Flux Query Language, &amp; Series Cardinality</i>. <code>https://docs.influxdata.com/influxdb/v2/</code></li>
  <li>Grafana Documentation. <i>Provisioning Datasources &amp; Dashboards</i>. <code>https://grafana.com/docs/grafana/latest/administration/provisioning/</code></li>
  <li>Eclipse Paho MQTT Python Client (<code>paho-mqtt</code> 2.x). <code>https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html</code></li>
</ol>
""")

    # --- 7. LAMPIRAN ---
    sec.append('<h2 class="sec-head">7. LAMPIRAN</h2>')
    sec.append("<p><b>7.1 Sampel Keluaran CSV 9 Kolom (<code>examples/sample_sensor_data.csv</code>):</b> baris referensi hasil ekspor resmi <code>scripts/export_csv.py</code> yang mencakup status <code>NORMAL</code> dan <code>ALERT</code> pada tiga sensor:</p>")
    sec.append(code_box("\n".join(sample_csv.splitlines()[:7])))

    sec.append(table(
        ["Layanan", "Endpoint Akses (K3s)", "Endpoint Akses (Docker Lab)", "Kredensial Default &amp; Catatan"],
        [
            ["<b>Grafana UI</b>", "<code>http://localhost</code> (Traefik <code>:80</code>)", "<code>http://localhost:3000</code>", "User: <code>admin</code> | Pass: <code>admin123</code>"],
            ["<b>InfluxDB 2.7</b>", "<code>http://localhost:8086</code> (<i>via port-forward</i>)", "<code>http://localhost:8086</code>", "User: <code>admin</code> | Pass: <code>admin12345</code> | Org: <code>iot-org</code> | Bucket: <code>data-sensor</code> | Token: <code>token-rahasia-kamu</code>"],
            ["<b>Mosquitto MQTT</b>", "<code>127.0.0.1:31883</code> (<code>NodePort</code>)", "<code>127.0.0.1:1883</code>", "<code>allow_anonymous true</code>, <code>persistence false</code>"]
        ],
        col_widths=["16%", "25%", "22%", "37%"],
        caption="Tabel 6. Ringkasan Endpoint Akses dan Kredensial Default Layanan"
    ))

    sec.append(callout_box(
        "7.2 Ringkasan Alur Demo Presentasi (8–10 Menit):",
        "(0–1,5m) Arsitektur &amp; bukti gagal permanen <code>docker-lab/</code> vs K3s; "
        "(1,5–3m) Live simulator &rarr; Grafana <code>http://localhost</code> (3 zona, <code>ALERT &gt;27°C</code>, Panel 5–6); "
        "(3–4,5m) <code>kubectl delete pod</code> (<i>Self-Healing</i> <code>~3,3s</code>) &amp; <i>Shared Sub</i> 30/30 unik; "
        "(4,5–6m) <i>Rolling Update</i> <code>v1 &rarr; v2 &rarr; v1</code> (42/42 gapless); "
        "(6–7,15m) Bukti isolasi <code>OOMKilled 137</code>; "
        "(7,15–8,30m) <i>HPA Flood</i> (<code>2 &rarr; 6</code> Pod pada <code>400%/50%</code>); "
        "(8,30–10m) Ketahanan PVC (<code>0</code> data hilang) &amp; ekspor CSV 9 kolom."
    ))

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Modul Praktikum: Edge Orchestration dengan K3s untuk Smart Datacenter DHT22 Monitoring</title>
<style>{build_css(logo_b64)}</style>
</head>
<body>
{"".join(sec)}
</body>
</html>
"""


def main() -> int:
    """Render HTML and compile MODUL_PRAKTIKUM_K3S_IOT_V2.pdf via headless Chrome."""
    output_pdf = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    tmp_html = os.path.join("/tmp", "modul_praktikum_k3s_iot_v2.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(build_html())

    try:
        subprocess.run(
            [
                "google-chrome",
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={output_pdf}",
                tmp_html,
            ],
            check=True,
        )
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)

    print(f"[OK] PDF baru berhasil dibuat: {output_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
