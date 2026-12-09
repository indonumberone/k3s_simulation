#!/usr/bin/env python3
"""Generate MODUL_PRAKTIKUM_K3S_IOT.pdf matching the layout of rencana_projek_edge_semester7.pdf."""

import html
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUTPUT = os.path.join(REPO_ROOT, "MODUL_PRAKTIKUM_K3S_IOT.pdf")

_BASH_CMDS = (
    r"sudo|kubectl|docker|python3|curl|mkdir|cp|chown|chmod|source|export|ufw|"
    r"systemctl|nproc|free|df|cd|rm|head|tail|wc|grep|newgrp|cat|trap|exit"
)
_PY_KEYWORDS = (
    r"import|from|def|class|return|if|elif|else|for|while|try|except|finally|"
    r"with|as|in|not|and|or|True|False|None|raise|break|continue|global|pass"
)

_PY_TOKEN_RE = re.compile(
    r'(?P<comment>#[^\n]*)'
    r'|(?P<tstring>"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\')'
    r'|(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<kw>\b(?:' + _PY_KEYWORDS + r')\b)'
)
_BASH_TOKEN_RE = re.compile(
    r'(?P<comment>(?:^|(?<=\s))#[^\n]*)'
    r'|(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<kw>\b(?:' + _BASH_CMDS + r')\b)'
)
_YAML_LINE_RE = re.compile(r"^(\s*-?\s*)([A-Za-z0-9_.-]+)(:)(.*)$")
_YAML_VAL_RE = re.compile(r'(?P<comment>(?<=\s)#[^\n]*)|(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')')


def _highlight_tokens(line: str, token_re: re.Pattern) -> str:
    """Single-pass HTML-safe syntax highlighter so attributes are never corrupted."""
    parts = []
    pos = 0
    for m in token_re.finditer(line):
        if m.start() > pos:
            parts.append(html.escape(line[pos : m.start()]))
        kind = m.lastgroup
        val = html.escape(m.group(0))
        if kind == "comment":
            parts.append(f'<span class="cm">{val}</span>')
        elif kind in ("string", "tstring"):
            parts.append(f'<span class="str">{val}</span>')
        elif kind == "kw":
            parts.append(f'<span class="kw">{val}</span>')
        else:
            parts.append(val)
        pos = m.end()
    if pos < len(line):
        parts.append(html.escape(line[pos:]))
    return "".join(parts)


def highlight_code(text: str, lang: str = "bash") -> str:
    """Apply safe semantic syntax highlighting matching the reference PDF."""
    lines = text.splitlines()
    if lang == "python":
        return _highlight_tokens("\n".join(lines), _PY_TOKEN_RE)
    if lang in ("bash", "sh"):
        return "\n".join(_highlight_tokens(line, _BASH_TOKEN_RE) for line in lines)
    if lang == "yaml":
        out = []
        for raw_line in lines:
            if raw_line.lstrip().startswith("#"):
                out.append(f'<span class="cm">{html.escape(raw_line)}</span>')
                continue
            m = _YAML_LINE_RE.match(raw_line)
            if m:
                indent, key, colon, rest = m.groups()
                rest_hl = _highlight_tokens(rest, _YAML_VAL_RE)
                out.append(
                    f'{html.escape(indent)}<span class="yk">{html.escape(key)}</span>'
                    f'{html.escape(colon)}{rest_hl}'
                )
            else:
                out.append(_highlight_tokens(raw_line, _YAML_VAL_RE))
        return "\n".join(out)
    return html.escape(text)


def code_block(text: str, lang: str = "bash", cls: str = "") -> str:
    """Render a styled preformatted code block."""
    extra = f" {cls}" if cls else ""
    return f'<pre class="code{extra}">{highlight_code(text.strip("\n"), lang)}</pre>'


def read_repo_file(rel_path: str) -> str:
    """Read an exact file from the repository for accurate embedded listings."""
    with open(os.path.join(REPO_ROOT, rel_path), "r", encoding="utf-8") as f:
        return f.read().strip("\n")


def table(headers: list[str], rows: list[list[str]], col_widths: list[str] | None = None, caption: str = "") -> str:
    """Render an academic bordered table with navy header."""
    cap = f'<p class="tbl-cap">{caption}</p>' if caption else ""
    ths = []
    for i, h in enumerate(headers):
        style = f' style="width:{col_widths[i]}"' if col_widths and i < len(col_widths) else ""
        ths.append(f"<th{style}>{h}</th>")
    trs = []
    for row in rows:
        tds = "".join(f"<td>{cell}</td>" for cell in row)
        trs.append(f"<tr>{tds}</tr>")
    return f'{cap}<table><thead><tr>{"".join(ths)}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


CSS = """
@page {
  size: A4;
  margin: 20mm 17mm 19mm 17mm;
  @top-left {
    content: "Workshop Edge Computing — Prodi Teknologi Rekayasa Internet (PENS)";
    font-family: "Liberation Sans", sans-serif;
    font-size: 8.2pt;
    color: #4b5563;
  }
  @top-right {
    content: "Modul Praktikum: Edge Orchestration K3s (k3s_iot)";
    font-family: "Liberation Sans", sans-serif;
    font-size: 8.2pt;
    color: #4b5563;
  }
  @bottom-right {
    content: "Halaman " counter(page) " dari " counter(pages);
    font-family: "Liberation Sans", sans-serif;
    font-size: 8.2pt;
    color: #4b5563;
  }
}
@page :first {
  @top-left { content: none; }
  @top-right { content: none; }
}
* { box-sizing: border-box; }
body {
  font-family: "Liberation Serif", serif;
  font-size: 9.7pt;
  line-height: 1.45;
  color: #111827;
  margin: 0;
  padding: 0;
  text-align: justify;
}
h1.doc-title {
  font-family: "Liberation Sans", sans-serif;
  font-size: 19pt;
  font-weight: 700;
  line-height: 1.24;
  color: #0f172a;
  margin: 0 0 10px 0;
  padding-bottom: 10px;
  border-bottom: 1.5px solid #cbd5e1;
  text-align: left;
}
.meta-sub {
  font-family: "Liberation Sans", sans-serif;
  font-size: 9.5pt;
  font-weight: 700;
  color: #111827;
  margin: 2px 0;
  text-align: left;
}
.meta-id {
  font-family: "Liberation Sans", sans-serif;
  font-size: 9.5pt;
  font-weight: 700;
  color: #111827;
  margin: 8px 0 4px 0;
}
ul, ol {
  margin: 4px 0 9px 0;
  padding-left: 20px;
}
li {
  margin-bottom: 3.5px;
}
p {
  margin: 0 0 8px 0;
}
h2 {
  font-family: "Liberation Sans", sans-serif;
  font-size: 12pt;
  font-weight: 700;
  color: #1e3a8a;
  text-transform: uppercase;
  border-bottom: 1.5px solid #cbd5e1;
  padding-bottom: 4px;
  margin: 18px 0 9px 0;
  break-after: avoid;
  text-align: left;
}
h3 {
  font-family: "Liberation Sans", sans-serif;
  font-size: 10.6pt;
  font-weight: 700;
  color: #1e40af;
  margin: 13px 0 5px 0;
  break-after: avoid;
  text-align: left;
}
h4.part {
  font-family: "Liberation Sans", sans-serif;
  font-size: 10.4pt;
  font-weight: 700;
  color: #1e3a8a;
  margin: 14px 0 5px 0;
  break-after: avoid;
  text-align: left;
}
p.substep {
  font-family: "Liberation Sans", sans-serif;
  font-size: 9.8pt;
  font-weight: 700;
  color: #111827;
  margin: 9px 0 4px 0;
  break-after: avoid;
  text-align: left;
}
p.file-label {
  font-family: "Liberation Mono", monospace;
  font-size: 8.7pt;
  font-weight: 700;
  color: #0f172a;
  margin: 8px 0 3px 0;
  break-after: avoid;
  text-align: left;
}
p.tbl-cap {
  font-family: "Liberation Sans", sans-serif;
  font-size: 9.2pt;
  font-weight: 700;
  color: #111827;
  margin: 10px 0 4px 0;
  break-after: avoid;
  text-align: left;
}
.callout {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-left: 4px solid #1e40af;
  border-radius: 4px;
  padding: 9px 12px;
  margin: 9px 0 11px 0;
  font-size: 9.2pt;
  break-inside: avoid;
}
.callout-title {
  font-family: "Liberation Sans", sans-serif;
  font-weight: 700;
  color: #0f172a;
  display: block;
  margin-bottom: 3px;
}
code {
  font-family: "Liberation Mono", monospace;
  font-size: 8.3pt;
  background: #f1f5f9;
  padding: 0.5px 3.5px;
  border-radius: 3px;
  color: #0f172a;
}
th code {
  background: rgba(255, 255, 255, 0.16);
  color: #ffffff;
}
pre.code {
  font-family: "Liberation Mono", monospace;
  font-size: 7.6pt;
  line-height: 1.35;
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  padding: 7px 10px;
  margin: 5px 0 9px 0;
  white-space: pre-wrap;
  word-break: break-word;
  color: #1e293b;
  text-align: left;
  break-inside: avoid;
}
pre.long-code {
  break-inside: auto;
}
pre.diagram {
  font-size: 7.2pt;
  line-height: 1.3;
  white-space: pre;
  overflow: hidden;
}
.cm { color: #64748b; font-style: italic; }
.kw { color: #1d4ed8; font-weight: 700; }
.yk { color: #1e40af; font-weight: 700; }
.str { color: #15803d; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 6px 0 12px 0;
  font-size: 8.2pt;
  line-height: 1.35;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th {
  background: #1e3a8a;
  color: #ffffff;
  font-family: "Liberation Sans", sans-serif;
  font-weight: 700;
  text-align: left;
  padding: 6px 8px;
  border: 1px solid #1e3a8a;
}
td {
  padding: 5px 8px;
  border: 1px solid #cbd5e1;
  vertical-align: top;
  text-align: left;
}
tbody tr:nth-child(even) td {
  background: #f8fafc;
}
"""


def build_html() -> str:
    """Construct complete HTML document matching reference PDF structure and depth."""
    sim_py = read_repo_file("esp32_simulator/main.py")
    proc_py = read_repo_file("processor/processor.py")
    proc_df = read_repo_file("processor/Dockerfile")
    sec_yaml = read_repo_file("k3s/00-secrets.yaml")
    mosq_yaml = read_repo_file("k3s/01-mosquitto.yaml")
    inf_yaml = read_repo_file("k3s/02-influxdb.yaml")
    proc_yaml = read_repo_file("k3s/03-processor.yaml")
    hpa_yaml = read_repo_file("k3s/05-processor-hpa.yaml")
    dc_yaml = read_repo_file("docker-lab/docker-compose.yml")
    build_sh = read_repo_file("scripts/build_and_import.sh")
    export_py = read_repo_file("scripts/export_csv.py")

    sections = []

    # --- PAGE 1 HEADER & SECTION 1 ---
    sections.append("""
<h1 class="doc-title">Modul Praktikum: Edge Orchestration dengan K3s untuk <i>Smart Datacenter DHT22 Monitoring</i> (<code>k3s_iot</code>)</h1>
<div class="meta-sub">Workshop Edge Computing</div>
<div class="meta-sub">Program Studi Teknologi Rekayasa Internet — Politeknik Elektronika Negeri Surabaya</div>
<div class="meta-id">Identitas Kelompok:</div>
<ul>
  <li><code>2423600032</code> — Ganendra Wishnu Wardhana</li>
  <li><code>2423600035</code> — Muqsith Barru Pamungkas</li>
  <li><code>2423600041</code> — Laevis Uriah Bangun</li>
</ul>
""")

    sections.append("<h2>1. TUJUAN, RASIONAL DESAIN, &amp; KERANGKA 5W + 1H</h2>")
    sections.append("""
<ul>
  <li>Mahasiswa mampu menjelaskan alasan arsitektural mengapa orkestrasi <b>K3s</b> digunakan pada lapisan <i>edge</i> dibandingkan kontainer tunggal (Docker/Docker Compose) maupun klaster Kubernetes penuh (<code>kubeadm</code>), serta dampak konsumsi memori komponen observabilitas modern.</li>
  <li>Mahasiswa mampu membangun dan mengoperasikan pipeline telemetri ruang server 3 zona (<code>core-network</code>, <code>storage-area</code>, <code>power-ups</code>) secara penuh dari simulator Python (<code>esp32_simulator/main.py</code>), broker lokal <b>Eclipse Mosquitto 2.0</b> (MQTT v5.0), pool worker (<code>iot-processor</code>), <b>InfluxDB 2.7</b>, hingga dashboard <b>Grafana 13.3.2</b>.</li>
  <li>Mahasiswa mampu memahami struktur proyek <code>k3s_iot</code>, fungsi teknis setiap berkas kode/manifest/skrip, interaksi antar-komponen pada <i>Data Plane</i> dan <i>Control Plane</i>, arti seluruh perintah CLI beserta flag-nya, serta penanganan galat (<i>error handling</i>) pada level aplikasi dan klaster.</li>
  <li>Mahasiswa mampu mengeksekusi dan menganalisis secara kuantitatif tujuh skenario uji klaster K3s (<i>End-to-End Alerting</i>, <i>Self-Healing</i>, <i>Horizontal Scaling + Shared Subscription</i>, <i>OOMKilled Exit Code 137</i>, <i>Zero-Downtime Rolling Update &amp; Rollback</i>, <i>Stateful PVC + Cold-Start</i>, dan <i>HPA Flood</i>) beserta ekspor CSV terstruktur.</li>
</ul>
""")

    sections.append("""
<div class="callout">
  <span class="callout-title">Mengapa Praktikum Ini Dirancang Seperti Ini (Evolusi Desain, Rasional Pedagogis, dan Batasan Masalah):</span>
  Dokumen ini merepresentasikan implementasi final proyek <code>k3s_iot</code> yang menyempurnakan rancangan awal <i>Smart Server Room Monitoring</i>. Empat alasan utama penyusunan modul seperti ini adalah:
  <br><b>(1) Broker Lokal (<code>Mosquitto NodePort 31883</code>) + Simulator CLI vs. Public Broker Relay:</b> Rancangan awal memakai Wokwi cloud dan <code>broker.emqx.io</code> yang rawan gagal akibat firewall/NAT kampus, tabrakan topik publik, serta mustahil dibanjiri untuk uji HPA. Simulator CLI lokal dengan <code>--mode flood</code> (50 siklus/detik), <code>--temp</code> deterministik, dan nomor urut <code>seq</code> mengatasi keterbatasan tersebut dan membuktikan nol duplikasi secara presisi.
  <br><b>(2) InfluxDB 2.7 + Grafana 13.3.2 vs. Flask + SQLite:</b> Menggantikan aplikasi web kustom dengan TSDB dan dashboard standar industri agar mahasiswa memahami desain skema (<i>tag cardinality</i> vs <i>field</i>), bahasa kueri Flux, dan <i>provisioning</i> deklaratif <code>ConfigMap</code>—dengan konsekuensi menaikkan batas minimum VM ke <b>4 GB RAM</b> karena Grafana membutuhkan ~299–359 MiB aktif (~752 MiB saat startup plugin).
  <br><b>(3) Lab Pembanding <code>docker-lab/</code> Sebelum K3s:</b> Praktikan terlebih dahulu menjalankan stack yang sama di Docker Compose (<code>restart: "no"</code>) lalu menghapus worker dengan <code>docker rm -f</code> untuk menyaksikan langsung kegagalan permanen kontainer non-orkestrasi sebelum beralih ke K3s.
  <br><b>(4) Keamanan &amp; Cold-Start Guard:</b> Kredensial dipisahkan ke <code>00-secrets.yaml</code>, InfluxDB dikunci sebagai <code>ClusterIP</code> (hanya dibuka sementara via <code>port-forward</code>), dan <code>wait_for_influxdb()</code> memastikan worker menunggu DB siap sebelum menerima pesan MQTT pertama.
  <br><i>Batasan Ruang Lingkup:</i> Praktikum berjalan pada klaster K3s single-node lokal tanpa TLS/autentikasi MQTT, tanpa <code>etcd</code> multi-node eksternal, dan tanpa perangkat keras ESP32 fisik.
</div>
""")

    sections.append("""
<div class="callout">
  <span class="callout-title">Pembagian Kerja Kelompok, Perangkat, dan Sumber Acuan:</span>
  Anggota kelompok bekerja paralel pada tahap penyiapan: satu anggota menyiapkan host Ubuntu Server, Python <code>.venv</code>, firewall UFW, dan K3s; satu anggota memvalidasi simulator <code>esp32_simulator/main.py</code>, lab pembanding <code>docker-lab/</code>, dan skrip ekspor CSV; serta satu anggota membangun image <code>iot-processor:v1</code>, manifest YAML K3s (<code>00</code>–<code>05</code>), dan provisioning Grafana. Seluruh 7 skenario pengujian dan presentasi dikerjakan bersama. Acuan teknis merujuk dokumentasi K3s, Kubernetes, OASIS MQTT v5.0 (§4.8.2), InfluxDB 2.7, dan Grafana Provisioning.
</div>
""")

    sections.append(table(
        ["Dimensi 5W+1H", "Penjelasan Mendetail pada Proyek &amp; Praktikum <code>k3s_iot</code>"],
        [
            ["<b>What</b><br>(Apa yang dibuat &amp; diuji)", "Sistem pemantauan suhu &amp; kelembapan ruang server 3 zona (<code>core-network</code>, <code>storage-area</code>, <code>power-ups</code>) berbasis pipeline <b>Simulator DHT22 &rarr; Mosquitto MQTT v5.0 &rarr; Python Worker (<code>iot-processor</code>) &rarr; InfluxDB 2.7 &rarr; Grafana 13.3.2</b> di atas klaster K3s single-node, disertai lab pembanding <code>docker-lab/</code>, utilitas <code>build_and_import.sh</code>, dan <code>export_csv.py</code>."],
            ["<b>Why</b><br>(Mengapa disusun demikian)", "Mengajarkan transisi nyata dari kontainer non-orkestrasi ke orkestrasi <i>edge</i>: ketiadaan <i>self-healing</i> di Docker Compose, efisiensi K3s single-binary, anti-duplikasi <i>Shared Subscription</i>, isolasi <code>cgroups</code> (<code>OOMKilled 137</code>), <i>zero-downtime rollout</i> via <code>/tmp/mqtt_ready</code>, strategi <code>Recreate</code> untuk volume RWO Grafana, dan penguncian akses database via <code>ClusterIP</code>."],
            ["<b>Who</b><br>(Siapa pelaku &amp; aktor sistem)", "<b>Manusia:</b> Kelompok mahasiswa TRI PENS (peran DevOps Host, IoT/Python Engineer, &amp; K8s/Observability Engineer) dan Dosen/Asisten penguji.<br><b>Sistem:</b> <code>esp32_simulator/main.py</code> (Edge Producer), Pod <code>mosquitto</code> (Broker), 2–6 Pod <code>iot-processor</code> (Stateless Worker), StatefulSet <code>influxdb-0</code> (TSDB), Pod <code>grafana</code> (UI), serta K3s Control Plane (API Server, Controller Manager, Scheduler, Kubelet, Traefik, Metrics Server)."],
            ["<b>When</b><br>(Kapan dijalankan)", "Dilaksanakan dalam <b>5 sesi terstruktur</b> (1 minggu): Sesi 1 (Setup VM &amp; <code>.venv</code>), Sesi 2 (Lab Docker Compose &amp; shutdown Docker), Sesi 3 (Build/Import image, <i>clean apply</i> K3s, uji <i>cold-start</i> &amp; End-to-End), Sesi 4 (Uji Control Plane: Self-Healing, Scaling, OOMKilled, Rolling Update), Sesi 5 (PVC Persistence, HPA Flood, &amp; Ekspor CSV)."],
            ["<b>Where</b><br>(Di mana komponen berjalan)", "Host/VM Ubuntu Server 22.04/24.04/26.04 LTS (min. <b>2 vCPU, 4 GB RAM, 20 GB Disk</b>; diverifikasi di <code>ganen-vm</code>, K3s <code>v1.37.3+k3s1</code>). Pemetaan akses: Host eksternal &rarr; <code>127.0.0.1:31883</code> (Mosquitto NodePort) &amp; <code>http://localhost:80</code> (Traefik Ingress); antar-Pod internal &rarr; <code>mosquitto:1883</code>, <code>influxdb:8086</code> (<code>ClusterIP</code>), <code>grafana:3000</code> (<code>ClusterIP</code>)."],
            ["<b>How</b><br>(Bagaimana seluruh alur bekerja)", "Menyiapkan <code>esp32_simulator/.venv</code> &rarr; menguji <code>docker-lab/</code> lalu <code>down -v</code> &rarr; build &amp; impor image lewat <code>scripts/build_and_import.sh</code> &rarr; menerapkan <code>kubectl apply -f k3s/</code> &rarr; memverifikasi 7 skenario kontrol &amp; data plane &rarr; mengekspor CSV 9 kolom lewat <code>port-forward :8086</code> + <code>scripts/export_csv.py</code>."]
        ],
        col_widths=["17%", "83%"],
        caption="Tabel 1. Matriks 5W + 1H Sistem dan Pelaksanaan Praktikum <code>k3s_iot</code>"
    ))

    sections.append(table(
        ["Kode", "Capaian Pembelajaran Mata Kuliah (CPMK)"],
        [
            ["<b>CPMK-1</b>", "Menjelaskan arsitektur <i>data plane</i> dan <i>control plane</i> serta rasional pemilihan K3s dibanding Docker Compose dan Kubernetes penuh."],
            ["<b>CPMK-2</b>", "Mengoperasikan komunikasi MQTT v5.0 (<code>QoS=1</code>, <code>clean_start=True</code>, <code>$share/</code>), merancang skema InfluxDB (<i>tag</i> vs <i>field cardinality</i>), dan provisioning Grafana."],
            ["<b>CPMK-3</b>", "Menguji dan menganalisis <i>self-healing</i>, <i>horizontal scaling</i> tanpa duplikasi, isolasi <code>OOMKilled 137</code>, <i>zero-downtime rolling update</i>, dan <i>HPA autoscaling</i>."],
            ["<b>CPMK-4</b>", "Mengelola persistensi volume stateful (<code>StatefulSet</code> + <code>PVC</code> + <code>Recreate</code>), menangani galat klaster (<i>cold-start</i>, <i>clock skew</i>, konflik strategi), dan mengekspor data CSV."]
        ],
        col_widths=["13%", "87%"],
        caption="Tabel 2. Capaian Pembelajaran Mata Kuliah (CPMK)"
    ))

    # --- 2. TOOLS, MEMORY, & PROJECT STRUCTURE ---
    sections.append("<h2>2. ALAT, BAHAN, SPESIFIKASI MINIMUM, &amp; STRUKTUR PROYEK</h2>")
    sections.append("<h3>2.1 Perangkat, Versi Image Terpin, &amp; Anggaran Memori Aktual</h3>")
    sections.append("""
<ul>
  <li><b>Edge Simulator Layer:</b> Python 3.10+ (<code>esp32_simulator/.venv</code> dengan <code>paho-mqtt==2.2.0</code>) menjalankan 3 sensor virtual DHT22: <code>dht22-01</code> (<code>core-network</code>, suhu dasar <code>23.0°C</code>), <code>dht22-02</code> (<code>storage-area</code>, <code>25.5°C</code>), dan <code>dht22-03</code> (<code>power-ups</code>, <code>27.0°C</code>).</li>
  <li><b>Edge Server &amp; Orkestrator:</b> PC/VM Ubuntu Server 22.04/24.04 LTS minimal <b>2 vCPU, 4 GB RAM, 20 GB Disk</b>, Docker Engine + Compose, dan K3s single-node (<code>containerd</code>, <code>CoreDNS</code>, <code>Traefik</code>, <code>local-path-provisioner</code>, <code>metrics-server</code>).</li>
  <li><b>Image Kontainer Terpin:</b> <code>eclipse-mosquitto:2.0</code>, <code>influxdb:2.7</code>, <code>grafana/grafana:13.3.2</code>, serta <code>iot-processor:v1</code> berbasis <code>python:3.11-slim</code> (<code>influxdb-client==1.50.0</code>, <code>paho-mqtt==2.2.0</code>).</li>
</ul>
""")

    sections.append(table(
        ["Komponen / Pod", "Requests / Limits YAML", "Konsumsi RAM Riil (<code>kubectl top</code>)", "Implikasi Kapasitas Host"],
        [
            ["<code>grafana</code> (<code>13.3.2</code>)", "Req: <code>100m / 512Mi</code><br>Lim: <code>500m / 1Gi</code>", "<code>299–359 MiB</code> aktif<br>(puncak startup <code>~752 MiB</code>)", "Menjadi dasar wajib batas minimal <b>4 GB RAM</b>; pada VM 2 GB rawan <i>OOM/swap thrashing</i>."],
            ["<code>influxdb-0</code> (<code>2.7</code>)", "Req: <code>100m / 256Mi</code><br>Lim: <code>500m / 512Mi</code>", "<code>100–143 MiB</code>", "Menampung indeks seri TSDB dan memproses kueri Flux 6 panel serta ekspor CSV."],
            ["<code>iot-processor</code> (<code>2–6</code> Pod)", "Req: <code>50m / 64Mi</code><br>Lim: <code>200m / 128Mi</code>", "<code>35–46 MiB</code> / Pod<br>(<code>~70 MiB</code> normal; <code>~210 MiB</code> saat 6 Pod)", "Limit <code>128Mi</code> memicu <code>OOMKilled 137</code> secara terkendali saat <code>SIMULATE_ALLOC_MB=150</code>."],
            ["<code>mosquitto</code> (<code>2.0</code>)", "Req: <code>25m / 32Mi</code><br>Lim: <code>100m / 64Mi</code>", "<code>1–2 MiB</code>", "Sangat ringan karena <code>persistence false</code> (tanpa menulis antrean pesan ke disk)."]
        ],
        col_widths=["21%", "21%", "24%", "34%"],
        caption="Tabel 3. Pengukuran RAM Aktual Tiap Pod dan Rasional Spesifikasi Minimum 4 GB"
    ))

    sections.append("<h3>2.2 Struktur Proyek &amp; Fungsi Setiap Berkas</h3>")
    sections.append(code_block("""
k3s_iot/
├── .gitignore                          # Abaikan .venv/, __pycache__/, *.tar, sensor_data.csv, exports/*.csv
├── README.md                           # Peta proyek, diagram arsitektur, Quick Start, dan tabel kredensial
├── MODUL_PRAKTIKUM_K3S_IOT.md          # Modul praktikum akademik lengkap (teori, 5 sesi, worksheet, rubrik)
├── MODUL_DAN_SKENARIO_UJI.md           # Catatan perbaikan teknis & hasil verifikasi 7 skenario uji klaster
├── RENCANA_KERJA_MODUL.md              # Dokumen rencana kerja 5 fase penyempurnaan proyek
├── MODUL_PRAKTIKUM_K3S_IOT.pdf         # Modul komprehensif cetak berformat PENS (dokumen ini)
├── esp32_simulator/
│   ├── main.py                         # Simulator 3 sensor DHT22 via MQTT v5.0 (normal, --temp, --mode flood)
│   ├── requirements.txt                # Pin versi paho-mqtt==2.2.0
│   └── .venv/                          # Python virtual environment terisolasi di host (lokal)
├── processor/
│   ├── processor.py                    # Worker MQTT Shared Sub -> cek DB -> evaluasi suhu -> tulis InfluxDB
│   ├── Dockerfile                      # Image python:3.11-slim dengan PYTHONUNBUFFERED=1
│   └── requirements.txt                # Pin influxdb-client==1.50.0 dan paho-mqtt==2.2.0
├── k3s/
│   ├── 00-secrets.yaml                 # Secret influxdb-secret & grafana-secret (pemisahan kredensial)
│   ├── 01-mosquitto.yaml               # ConfigMap, Deployment eclipse-mosquitto:2.0, Service NodePort 31883
│   ├── 02-influxdb.yaml                # StatefulSet influxdb:2.7, PVC 1Gi, probes /health, Service ClusterIP
│   ├── 03-processor.yaml               # Deployment iot-processor (RollingUpdate maxUnavailable=0, probes)
│   ├── 04-grafana.yaml                 # PVC 1Gi, ConfigMap provisioning & 6 panel, Deployment Recreate, Ingress
│   └── 05-processor-hpa.yaml           # HorizontalPodAutoscaler autoscaling/v2 (2..6 Pod, target CPU 50%)
├── grafana/
│   └── dashboards/iot-datacenter.json  # Salinan JSON dashboard terbaca manusia selaras k3s/04-grafana.yaml
├── docker-lab/
│   ├── docker-compose.yml              # Stack pembanding non-orchestrated (restart: "no")
│   ├── mosquitto.conf                  # listener 1883, allow_anonymous true, persistence false
│   ├── README.md                       # Panduan eksperimen docker rm -f dan mematikan Docker daemon
│   └── grafana/provisioning/...        # Provisioning datasource & dashboard identik untuk Docker Compose
├── scripts/
│   ├── build_and_import.sh             # Build image -> save /tmp -> k3s ctr images import -> auto cleanup .tar
│   ├── export_csv.py                   # Ekspor bucket data-sensor ke CSV 9 kolom memakai stdlib HTTP
│   └── generate_pdf.py                 # Generator HTML/CSS ke PDF via Headless Chrome
├── examples/
│   └── sample_sensor_data.csv          # Sampel referensi 18 baris CSV terverifikasi (seq 16..33)
├── exports/
│   ├── .gitkeep                        # Penanda direktori agar folder exports/ tercatat di Git
│   └── sensor_data.csv                 # Dump lokal data riil (117.015 baris, diabaikan oleh .gitignore)
└── docs/
    ├── PRESENTASI_DOSEN.md             # Naskah live demo 8-10 menit, slide outline, dan 7 Q&A dosen
    └── archive/
        └── perbedaan_modul_dan_implementasi_k3s_iot.md  # Arsip audit historis (5 Des) sebelum perbaikan
""", "bash"))

    sections.append(table(
        ["Berkas", "Fungsi Mendetail, Kontrak Input/Output, &amp; Peran Arsitektural"],
        [
            ["<code>esp32_simulator/main.py</code>", "Mengirim JSON <code>{\"sensor_id\",\"zone\",\"seq\",\"temp\",\"humidity\",\"timestamp\"}</code> setiap siklus via MQTT v5.0 (<code>QoS=1</code>, <code>clean_start=True</code>). Mendukung flag <code>--broker</code>, <code>--port</code> (<code>31883</code> K3s / <code>1883</code> Docker), <code>--interval</code>, <code>--mode</code> (<code>normal</code>/<code>flood</code> <code>0.02</code>s), <code>--temp</code>, <code>--humidity</code>, <code>--sensor</code>, <code>--client-id</code>, dan <code>--count</code>."],
            ["<code>processor/processor.py</code>", "Worker <i>stateless</i>: mereset <code>/tmp/mqtt_ready</code> &rarr; registrasi <code>SIGTERM</code> &rarr; <code>trigger_memory_allocation()</code> jika <code>SIMULATE_ALLOC_MB&gt;0</code> &rarr; <code>wait_for_influxdb()</code> (<code>/ping</code> tiap 2s) &rarr; subscribe <code>$share/processor-group/datacenter/#</code> dengan client ID <code>proc-&lt;POD&gt;</code> &rarr; membakar CPU (<code>CPU_BURN_ITER</code>) &rarr; evaluasi <code>ALERT</code> vs <code>NORMAL</code> &rarr; tulis <code>Point(\"server_room\")</code> sinkron ke InfluxDB."],
            ["<code>processor/Dockerfile</code> &amp; <code>requirements.txt</code>", "Membangun image <code>python:3.11-slim</code> dengan <code>ENV PYTHONUNBUFFERED=1</code> dan <code>CMD [\"python\", \"-u\", \"processor.py\"]</code> agar output log langsung terbaca di <code>kubectl logs</code>."],
            ["<code>k3s/00-secrets.yaml</code>", "Menyimpan <code>influxdb-secret</code> &amp; <code>grafana-secret</code> untuk memisahkan kata sandi dan token dari definisi workload."],
            ["<code>k3s/01-mosquitto.yaml</code>", "Mendefinisikan <code>ConfigMap mosquitto-config</code> (<code>listener 1883</code>, <code>allow_anonymous true</code>, <code>persistence false</code>), <code>Deployment mosquitto</code> (probe TCP 1883), dan <code>Service NodePort 31883</code>."],
            ["<code>k3s/02-influxdb.yaml</code>", "Mendefinisikan <code>StatefulSet influxdb</code> (UID/GID <code>1000</code>, <code>influxdb:2.7</code>, <code>DOCKER_INFLUXDB_INIT_MODE=setup</code>, probe HTTP <code>/health</code>, PVC <code>1Gi</code> <code>local-path</code>) dan <code>Service ClusterIP :8086</code>."],
            ["<code>k3s/03-processor.yaml</code>", "Mendefinisikan <code>Deployment iot-processor</code> (<code>replicas: 2</code>, <code>imagePullPolicy: Never</code>, <code>RollingUpdate maxSurge: 1 / maxUnavailable: 0</code>, <code>limits.memory: 128Mi</code>, <code>readinessProbe</code> <code>/tmp/mqtt_ready</code>)."],
            ["<code>k3s/04-grafana.yaml</code> &amp; <code>grafana/dashboards/iot-datacenter.json</code>", "Mendefinisikan <code>grafana-pvc</code> (<code>1Gi</code> RWO), <code>ConfigMap</code> provisioning datasource Flux &amp; 6 panel dashboard (default <code>now-5m</code>, Panel 6 <code>drop</code> kolom internal), <code>Deployment grafana</code> (<code>strategy: Recreate</code>, UID <code>472</code>, probe <code>/api/health</code>), <code>Service :3000</code>, dan <code>Ingress</code> Traefik <code>:80</code>."],
            ["<code>k3s/05-processor-hpa.yaml</code>", "Mendefinisikan <code>HorizontalPodAutoscaler</code> (<code>autoscaling/v2</code>) target <code>Deployment/iot-processor</code> dengan <code>minReplicas: 2</code>, <code>maxReplicas: 6</code>, target CPU <code>50%</code>, dan <code>stabilizationWindowSeconds: 30</code>."],
            ["<code>docker-lab/*</code>", "Lingkungan pembanding Docker Compose (4 layanan dengan <code>restart: \"no\"</code> dan override port opsional <code>GRAFANA_PORT</code>) untuk membuktikan tidak adanya <i>self-healing</i> tanpa K3s."],
            ["<code>scripts/build_and_import.sh</code>", "Skrip Bash (<code>set -euo pipefail</code> + <code>trap cleanup EXIT</code>) untuk build Docker, simpan sementara ke <code>/tmp</code>, impor ke <code>k3s ctr</code>, lalu hapus <code>.tar</code> otomatis."],
            ["<code>scripts/export_csv.py</code>", "Klien HTTP Flux berbasis Python stdlib yang mengekspor seluruh pengukuran <code>server_room</code> terurut waktu menjadi CSV 9 kolom standar, lengkap dengan validasi regex <code>--start</code> dan penanganan galat HTTP/jaringan."],
            ["<code>examples/sample_sensor_data.csv</code>", "18 baris sampel referensi CSV terverifikasi (<code>seq 16..33</code>, mencakup <code>NORMAL</code> &amp; <code>ALERT</code> serta 3 sensor)."],
            ["<code>docs/PRESENTASI_DOSEN.md</code> &amp; <code>docs/archive/*</code>", "Panduan presentasi 8–10 menit + 7 Q&amp;A dosen, serta arsip dokumen audit historis 5 Desember."]
        ],
        col_widths=["25%", "75%"],
        caption="Tabel 4. Inventaris Lengkap dan Fungsi Teknis Seluruh Berkas dalam Repositori"
    ))

    # --- 3. INTERACTION & CONTRACT ---
    sections.append("<h2>3. DASAR TEORI, INTERAKSI SISTEM, &amp; KONTRAK ANTAR-KOMPONEN</h2>")
    sections.append("<h3>3.1 Arsitektur &amp; Alur Interaksi Data Plane dan Control Plane</h3>")
    sections.append(code_block("""
[ HOST / EDGE DEVICE LAYER ]                  [ K3s SINGLE-NODE CLUSTER (ganen-vm) ]
+----------------------------+  MQTT v5.0     +----------------------------------------------------+
| esp32_simulator/main.py    | -------------> | Service: mosquitto (NodePort 31883 -> 1883)        |
| - 3 DHT22 Virtual Sensors  | 127.0.0.1      | Pod: mosquitto (eclipse-mosquitto:2.0, pers=false) |
| - QoS=1, clean_start=True  | :31883         +-------------------------+--------------------------+
| - seq, timestamp (ms)      |                                          | $share/processor-group/datacenter/#
+----------------------------+                                          v (load-balanced round-robin)
                                              +----------------------------------------------------+
[ OPERATOR / EKSPOR CSV ]                     | Deployment: iot-processor (HPA min=2 .. max=6)     |
+----------------------------+                | - wait_for_influxdb() -> /ping retry tiap 2s       |
| scripts/export_csv.py      |                | - readinessProbe: test -f /tmp/mqtt_ready          |
| (port-forward :8086)       |                | - Tag processed_by, app_version, status            |
+-------------+--------------+                +-------------------------+--------------------------+
              | Flux POST /api/v2/query                                 | InfluxDB Line Protocol (HTTP :8086)
              |                                                         v
              +-----------------------------> +----------------------------------------------------+
                                              | Service: influxdb (ClusterIP :8086 - Internal)     |
                                              | StatefulSet: influxdb-0 + PVC local-path (1Gi RWO) |
                                              +-------------------------+--------------------------+
                                                                        ^ Flux POST (Internal DNS)
[ ADMIN / DOSEN BROWSER ]                                               |
+----------------------------+  HTTP :80      +-------------------------+--------------------------+
| http://localhost           | -------------> | Ingress: grafana-ingress (Traefik)                 |
| (6 Panel, now-5m, 5s)      |                | Service: grafana (ClusterIP :3000)                 |
+----------------------------+                | Deployment: grafana (Recreate) + grafana-pvc (1Gi) |
                                              +----------------------------------------------------+
""", "diagram"))

    sections.append("""
<p>Bagaimana seluruh komponen sistem berinteraksi satu sama lain:</p>
<ol>
  <li><b>Producer &rarr; Broker:</b> <code>esp32_simulator/main.py</code> mempublikasikan JSON ke <code>127.0.0.1:31883</code> pada topik <code>datacenter/{zone}/{sensor_id}</code> dengan <code>QoS=1</code> (mendapat konfirmasi <code>PUBACK</code>) dan <code>clean_start=True</code>.</li>
  <li><b>Broker &rarr; Worker Pool:</b> Setiap Pod <code>iot-processor</code> memakai client ID unik <code>proc-&lt;POD_NAME&gt;</code> dan berlangganan <code>$share/processor-group/datacenter/#</code> (OASIS MQTT v5.0 §4.8.2). Mosquitto membagi pesan secara bergiliran ke tepat satu worker aktif sehingga skala <code>2..6</code> Pod tidak menimbulkan duplikasi.</li>
  <li><b>Worker &rarr; TSDB:</b> Saat startup, <code>wait_for_influxdb()</code> memastikan <code>http://influxdb:8086/ping</code> siap sebelum koneksi MQTT dimulai. Di <code>on_message()</code>, worker mengevaluasi <code>temp &gt; TEMP_THRESHOLD</code> (<code>27.0°C</code>), menyematkan tag <code>processed_by</code>, <code>app_version</code>, dan <code>status</code>, lalu menulis sinkron ke measurement <code>server_room</code>.</li>
  <li><b>TSDB &rarr; Visualisasi &amp; Browser:</b> Grafana membaca <code>http://influxdb:8086</code> via DNS internal dengan token dari <code>Secret</code>, lalu mengeksekusi kueri Flux 6 panel tiap 5 detik (Panel 6 memakai <code>drop(columns: ["_start", "_stop", "_measurement"])</code> dan default rentang <code>now-5m</code>). Traefik <code>Ingress</code> melayani akses pengguna di <code>http://localhost:80</code>.</li>
  <li><b>Control Plane &amp; Ekspor Data:</b> <code>Kubelet</code> memantau <code>readinessProbe</code>/<code>livenessProbe</code> tiap layanan; <code>metrics-server</code> menyuplai beban CPU ke <code>iot-processor-hpa</code>; sementara operator memakai <code>kubectl port-forward svc/influxdb 8086:8086</code> untuk mengekspor CSV via <code>scripts/export_csv.py</code>.</li>
</ol>
""")

    sections.append(table(
        ["Layanan / Workload", "Variabel / Kunci", "Nilai Default (v1)", "Sumber &amp; Fungsi Kontrak"],
        [
            ["<code>iot-processor</code>", "<code>MQTT_HOST</code> / <code>MQTT_PORT</code>", "<code>mosquitto</code> / <code>1883</code>", "Manifest <code>03-processor.yaml</code>: alamat DNS internal Mosquitto."],
            ["<code>iot-processor</code>", "<code>MQTT_TOPIC</code> / <code>MQTT_SHARE_GROUP</code>", "<code>datacenter/#</code> / <code>processor-group</code>", "Membentuk topik shared <code>$share/processor-group/datacenter/#</code>."],
            ["<code>iot-processor</code>", "<code>TEMP_THRESHOLD</code> / <code>APP_VERSION</code>", "<code>27.0</code> / <code>v1</code> (uji v2: <code>32.0</code> / <code>v2</code>)", "Ambang evaluasi <code>ALERT</code> dan penanda versi di InfluxDB."],
            ["<code>iot-processor</code>", "<code>SIMULATE_ALLOC_MB</code> / <code>CPU_BURN_ITER</code>", "<code>0</code> / <code>0</code>", "Saklar uji <code>OOMKilled</code> (<code>150</code>) dan beban SHA-256 HPA (<code>15000</code>)."],
            ["<code>iot-processor</code>", "<code>INFLUX_URL</code> / <code>TOKEN</code> / <code>ORG</code> / <code>BUCKET</code>", "<code>http://influxdb:8086</code> / <code>Secret</code>", "Disuntikkan lewat <code>secretKeyRef: influxdb-secret</code>."],
            ["<code>influxdb-0</code>", "<code>DOCKER_INFLUXDB_INIT_*</code>", "<code>setup</code>, <code>admin</code>, <code>iot-org</code>, <code>data-sensor</code>", "Inisialisasi otomatis org, bucket, user, dan token dari <code>Secret</code>."],
            ["<code>grafana</code>", "<code>GF_SECURITY_ADMIN_*</code> &amp; <code>GF_DASHBOARDS_DEFAULT_HOME_DASHBOARD_PATH</code>", "<code>admin</code> / <code>admin123</code>; <code>/etc/grafana/dashboards/iot-datacenter.json</code>", "Login admin dari <code>grafana-secret</code> &amp; set Home Dashboard otomatis."]
        ],
        col_widths=["18%", "27%", "25%", "30%"],
        caption="Tabel 5. Kontrak Environment Variables, Secret, dan Layanan Klaster"
    ))

    sections.append("<h3>3.2 Desain Skema InfluxDB (Tag vs. Field Cardinality) &amp; Kueri Panel 6</h3>")
    sections.append("""
<p>InfluxDB mengindeks <b>tag</b> untuk penyaringan dan pengelompokan cepat, sedangkan <b>field</b> menyimpan nilai numerik tanpa diindeks sebagai kunci seri global. Pada <code>build_influx_point()</code> di <code>processor/processor.py</code>, atribut bernilai terbatas (<code>sensor_id</code>, <code>zone</code>, <code>processed_by</code>, <code>app_version</code>, <code>status</code>) dijadikan <b>tag</b>, sementara nilai kontinu/inkremental (<code>temperature</code>, <code>humidity</code>, <code>seq</code>, <code>client_ts_ms</code>) dijadikan <b>field</b>. Menjadikan <code>seq</code> sebagai tag akan menciptakan jutaan kombinasi seri baru di RAM (<i>unbounded series cardinality</i>) yang merusak efisiensi memori. Pada Panel 6 Grafana, operator <code>|&gt; drop(columns: ["_start", "_stop", "_measurement"])</code> membersihkan kolom internal InfluxDB agar UI hanya menampilkan 9 kolom operasional relevan.</p>
""")

    # --- 4. STEPS, CODE, TESTING, ERROR HANDLING, COMMANDS ---
    sections.append("<h2>4. LANGKAH KERJA DETAIL, REFERENSI KODE, PENGUJIAN, &amp; PENANGANAN ERROR</h2>")

    sections.append('<h4 class="part">Bagian A — Penyiapan Host Ubuntu, Virtual Environment, Docker, dan K3s</h4>')
    sections.append(code_block("""
# 1. Periksa kelayakan CPU, RAM, dan ruang disk (minimal 2 vCPU, 4 GB RAM, 20 GB Disk)
nproc && free -h && df -h /

# 2. Pasang utilitas dasar & buat virtual environment simulator agar bebas bentrok PEP 668
sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip curl git ufw
cd ~/k3s_iot
python3 -m venv esp32_simulator/.venv
./esp32_simulator/.venv/bin/pip install --upgrade pip
./esp32_simulator/.venv/bin/pip install -r esp32_simulator/requirements.txt

# 3. Pasang Docker Engine + Compose plugin, lalu tambahkan user aktif ke grup docker
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER" && newgrp docker

# 4. Pasang K3s single-node dan siapkan kubeconfig untuk user non-root
curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--write-kubeconfig-mode 644" sh -
mkdir -p ~/.kube && sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown "$(id -u):$(id -g)" ~/.kube/config && chmod 600 ~/.kube/config
kubectl get nodes && kubectl get pods -A

# 5. Buka port firewall UFW hanya untuk layanan eksternal yang sah
sudo ufw allow 22/tcp && sudo ufw allow 80/tcp && sudo ufw allow 31883/tcp && sudo ufw enable
""", "bash"))

    sections.append('<h4 class="part">Bagian B — Implementasi Kode Simulator, Worker Processor, &amp; Manifest Inti K3s</h4>')
    sections.append('<p class="file-label">processor/processor.py (Implementasi Lengkap Worker K3s):</p>')
    sections.append(code_block(proc_py, "python", "long-code"))
    sections.append('<p class="file-label">processor/Dockerfile &amp; k3s/00-secrets.yaml &amp; k3s/05-processor-hpa.yaml:</p>')
    sections.append(code_block(proc_df + "\n---\n# k3s/00-secrets.yaml\n" + sec_yaml + "\n---\n# k3s/05-processor-hpa.yaml\n" + hpa_yaml, "yaml"))
    sections.append('<p class="file-label">k3s/01-mosquitto.yaml &amp; k3s/03-processor.yaml:</p>')
    sections.append(code_block(mosq_yaml + "\n---\n# k3s/03-processor.yaml\n" + proc_yaml, "yaml", "long-code"))

    sections.append('<h4 class="part">Bagian C — Lab Pembanding Docker Compose (<code>docker-lab/</code>)</h4>')
    sections.append(code_block("""
cd ~/k3s_iot/docker-lab
GRAFANA_PORT=3003 docker compose up -d --build   # Port default 3000; pakai 3003 jika 3000 terpakai
docker compose logs processor                    # Verifikasi wait_for_influxdb() menunggu DB siap
cd .. && ./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py --port 1883 --interval 0.5 --count 3
python3 scripts/export_csv.py --output /tmp/docker_lab_test.csv && head -n 5 /tmp/docker_lab_test.csv

# Eksperimen pembanding (tanpa orchestrator): hapus kontainer worker dan periksa status
docker rm -f docker-lab-processor-1
docker compose -f docker-lab/docker-compose.yml ps -a   # Terbukti worker mati permanen (0 replika)

# Bersihkan lab sebelum beralih ke K3s (dan matikan Docker daemon jika RAM VM <= 4 GB)
docker compose -f docker-lab/docker-compose.yml down -v
# sudo systemctl disable --now docker docker.socket containerd
""", "bash"))

    sections.append('<h4 class="part">Bagian D — Build, Impor Image (<code>build_and_import.sh</code>), Clean Apply, &amp; Ekspor CSV (<code>export_csv.py</code>)</h4>')
    sections.append(code_block("""
sudo systemctl start k3s
./scripts/build_and_import.sh     # Build iot-processor:v1 -> /tmp/*.tar -> k3s ctr import -> hapus .tar
kubectl apply -f k3s/
kubectl rollout status deploy/mosquitto deploy/iot-processor deploy/grafana --timeout=180s
kubectl rollout status sts/influxdb --timeout=180s
kubectl get deploy,sts,pods,svc,pvc,hpa,ingress

# Ekspor seluruh isi bucket data-sensor ke CSV terstruktur via port-forward
kubectl port-forward svc/influxdb 8086:8086 &
python3 scripts/export_csv.py --start 0 --output exports/sensor_data.csv
""", "bash"))

    sections.append('<h4 class="part">Bagian E — Pengujian Lengkap 7 Skenario K3s: Apa yang Diuji, Prosedur, &amp; Hasil Aktual</h4>')
    sections.append("""
<p class="substep">j. Skenario 1 — Pipeline End-to-End, Klasifikasi Ambang Suhu, &amp; Validasi 6 Panel Grafana</p>
<p><b>Yang diuji:</b> Keterhubungan penuh <code>esp32_simulator</code> &rarr; Mosquitto (<code>31883</code>) &rarr; <code>iot-processor</code> &rarr; InfluxDB &rarr; Grafana, akurasi <code>TEMP_THRESHOLD=27.0°C</code> (<code>NORMAL</code> vs <code>ALERT</code>), serta tampilan Panel 6 bebas kolom internal pada rentang <code>now-5m</code>.</p>
""")
    sections.append(code_block("""
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --interval 0.5 --count 2
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --temp 31.5 --interval 0.5 --count 2
kubectl logs -l app=iot-processor --tail=20
# Verifikasi aktual (ganen-vm): 12 baris (6 NORMAL, 6 ALERT) tersimpan dengan app_version=v1;
# seluruh 6 panel Grafana via http://localhost mengembalikan HTTP 200 (time: now-5m,
# Panel 6 cols: ['_time','app_version','processed_by','sensor_id','status','zone','humidity','seq','temperature']).
""", "bash"))

    sections.append("""
<p class="substep">k. Skenario 2 — <i>Self-Healing</i> (<i>Reconciliation Loop</i>) vs. Kegagalan Docker Lab</p>
<p><b>Yang diuji:</b> Kemampuan <code>ReplicaSet Controller</code> mendeteksi hilangnya Pod dan menyalakan pengganti hingga lolos <code>readinessProbe</code> <code>/tmp/mqtt_ready</code> secara otomatis.</p>
""")
    sections.append(code_block("""
kubectl get pods -l app=iot-processor -w   # Terminal A (pantau waktu pemulihan)
kubectl delete pod "$(kubectl get pods -l app=iot-processor -o jsonpath='{.items[0].metadata.name}')"
# Hasil aktual: Pod iot-processor-7c7c6fdb68-rt6ng digantikan h674s; status 2/2 Ready pulih dalam 3.31 detik.
""", "bash"))

    sections.append("""
<p class="substep">l. Skenario 3 — <i>Horizontal Scaling</i> &amp; MQTT v5.0 <i>Shared Subscription</i> (Nol Duplikasi)</p>
<p><b>Yang diuji:</b> Pembuktian bahwa penskalaan ke 3 worker tidak menduplikasi penulisan data berkat <code>$share/processor-group/datacenter/#</code> melalui pengecekan keunikan <code>seq</code> dan sebaran <code>processed_by</code>.</p>
""")
    sections.append(code_block("""
kubectl scale deploy/iot-processor --replicas=3 && kubectl rollout status deploy/iot-processor
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --interval 0.1 --count 10
# Hasil aktual: Dari 30 pesan (seq 1..30), InfluxDB mencatat tepat 30 baris unik (min=1, max=30)
# dengan pembagian beban sempurna 10 / 10 / 10 pada Pod ccsqn, h674s, dan xt4xn.
kubectl scale deploy/iot-processor --replicas=2
""", "bash"))

    sections.append("""
<p class="substep">m. Skenario 4 — <i>Resource Isolation</i> (<code>cgroups</code> Limit <code>128Mi</code> &amp; <code>OOMKilled Exit Code 137</code>)</p>
<p><b>Yang diuji:</b> Penegakan batas memori kernel Linux saat satu Pod mengalami kebocoran memori agar Pod sehat, Mosquitto, InfluxDB, dan Grafana tidak terdampak.</p>
""")
    sections.append(code_block("""
kubectl set env deploy/iot-processor SIMULATE_ALLOC_MB=150
kubectl get pods -w
kubectl describe pod -l app=iot-processor | grep -A 10 "Last State"
kubectl set env deploy/iot-processor SIMULATE_ALLOC_MB=0 && kubectl rollout status deploy/iot-processor
# Hasil aktual: Pod baru wp746 dihentikan kernel dengan Reason: OOMKilled, Exit Code: 137 (limits.memory: 128Mi);
# dua Pod lama yang sehat, mosquitto, influxdb-0, dan grafana tetap 1/1 Running (RESTARTS: 0).
""", "bash"))

    sections.append("""
<p class="substep">n. Skenario 5 — <i>Rolling Update &amp; Rollback Zero-Downtime</i> (<code>v1 &rarr; v2 &rarr; v1</code>)</p>
<p><b>Yang diuji:</b> Pergantian versi &amp; ambang suhu (<code>v1 27.0°C &rarr; v2 32.0°C &rarr; v1</code>) saat trafik konstan <code>29.0°C</code> aktif guna membuktikan 0 pesan terbuang (<code>gapless seq</code>).</p>
""")
    sections.append(code_block("""
# Terminal A (pengirim kontinu suhu konstan 29.0°C):
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --temp 29.0 --interval 0.5 --sensor dht22-01
# Terminal B (update lalu rollback):
kubectl set env deploy/iot-processor TEMP_THRESHOLD=32.0 APP_VERSION=v2 && kubectl rollout status deploy/iot-processor
kubectl rollout undo deploy/iot-processor && kubectl rollout status deploy/iot-processor
# Hasil aktual: Published=42, Stored=42 (seq 1..42, gapless=True, exact_match=True):
# 24 entri ('v1', 'ALERT') dan 18 entri ('v2', 'NORMAL') tanpa jeda.
""", "bash"))

    sections.append("""
<p class="substep">o. Skenario 6 &amp; 7 — Persistensi Stateful (<code>PVC + Recreate</code>), <i>Cold-Start</i> DB, <i>HPA Flood</i>, &amp; Ekspor CSV</p>
<p><b>Yang diuji:</b> Ketahanan baris InfluxDB &amp; konfigurasi Grafana pasca penghapusan Pod, mekanisme <code>wait_for_influxdb()</code>, autoscaling HPA saat beban CPU melonjak, dan integritas ekspor CSV 9 kolom.</p>
""")
    sections.append(code_block("""
# Skenario 6 (Hapus influxdb-0, grafana, & satu worker bersamaan untuk menguji PVC + wait_for_influxdb):
kubectl delete pod influxdb-0 "$(kubectl get pod -l app=grafana -o jsonpath='{.items[0].metadata.name}')" "$(kubectl get pod -l app=iot-processor -o jsonpath='{.items[0].metadata.name}')"
kubectl rollout status sts/influxdb deploy/grafana deploy/iot-processor --timeout=120s
# Hasil aktual: Pulih 16.25 detik; worker baru rt6ng menunggu /ping OK; jumlah baris DB tetap 117.003 (0 hilang).

# Skenario 7 (HPA Flood Mode + CPU_BURN_ITER=15000):
kubectl set env deploy/iot-processor CPU_BURN_ITER=15000 && kubectl rollout status deploy/iot-processor
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --mode flood --client-id flood-1 &
./esp32_simulator/.venv/bin/python esp32_simulator/main.py --mode flood --client-id flood-2 &
kubectl get hpa iot-processor-hpa -w
# Hasil aktual: CPU naik dari 13%/50% ke 400%/50% (200m/Pod, 35Mi RAM) -> HPA scale-up ke puncak 6 replika;
# setelah flood dihentikan & CPU_BURN_ITER=0 diterapkan, kembali tenang di 2 replika (cpu: 12%/50%).
# Ekspor CSV akhir via scripts/export_csv.py mencatat 117.015 baris valid ke exports/sensor_data.csv.
""", "bash"))

    sections.append('<h4 class="part">Bagian F — Penanganan Error Lengkap (Level Kode Aplikasi &amp; Level Klaster/VM)</h4>')
    sections.append(table(
        ["Komponen / Lapisan", "Skenario Error / Kegagalan", "Penanganan di Kode / Prosedur Pemulihan Operasional"],
        [
            ["<b><code>esp32_simulator/main.py</code></b>", "Mosquitto belum siap atau terputus saat startup; sinyal interupsi <code>Ctrl+C</code> / <code>SIGTERM</code>.", "Loop retry <code>client.connect()</code> tiap 2 detik sampai <code>_running=False</code>; blok <code>finally</code> selalu menutup thread jaringan via <code>loop_stop()</code> dan <code>disconnect()</code>."],
            ["<b><code>processor/processor.py</code></b>", "InfluxDB masih inisialisasi <i>cold-start</i>; payload JSON rusak atau tanpa field <code>temp/humidity</code>; Pod menerima <code>SIGTERM</code>.", "1) <code>wait_for_influxdb()</code> polling <code>influx_client.ping()</code> tiap 2s sebelum menyentuh Mosquitto.<br>2) Loop retry koneksi Mosquitto tiap 2s.<br>3) Blok <code>try/except</code> di <code>on_message</code> menangkap pesan rusak ke log tanpa memicu <i>crash loop</i>.<br>4) <code>handle_sigterm()</code> &amp; <code>on_disconnect()</code> langsung menghapus <code>/tmp/mqtt_ready</code>."],
            ["<b><code>scripts/export_csv.py</code></b>", "Argumen <code>--start</code> ilegal; token salah (HTTP 401); atau <code>port-forward</code> belum aktif (<code>URLError</code>).", "Validasi regex <code>^[A-Za-z0-9_.:+-]+$</code> &amp; <i>escaping</i> string Flux; blok <code>HTTPError</code> mencetak kode/pesan server; blok <code>URLError</code> mencetak petunjuk menjalankan <code>kubectl port-forward svc/influxdb 8086:8086</code>."],
            ["<b><code>scripts/build_and_import.sh</code></b>", "Gagal saat <code>docker build</code> atau <code>k3s ctr images import</code> sehingga arsip <code>.tar</code> berpotensi tersisa di <code>/tmp</code>.", "Menggunakan <code>set -euo pipefail</code> dan <code>trap cleanup EXIT</code> agar berkas sementara <code>/tmp/iot-processor.*.tar</code> otomatis terhapus baik saat sukses maupun gagal."],
            ["<b>Klaster — Clock Skew</b>", "VM habis <i>suspend/sleep</i>: Grafana <code>502 Bad Gateway</code> atau <code>kubectl top</code> error <code>401 Unauthorized</code> (<code>service account token is not valid yet</code>).", "Restart Pod <code>kube-system</code> terkait agar Kubelet menerbitkan token baru:<br><code>kubectl delete pod -n kube-system -l app.kubernetes.io/name=traefik</code><br><code>kubectl delete pod -n kube-system -l k8s-app=metrics-server</code>"],
            ["<b>Klaster — Strategy Conflict</b>", "Error <code>spec.strategy.rollingUpdate: Forbidden</code> ketika mengubah strategi Deployment dari <code>RollingUpdate</code> menjadi <code>Recreate</code>.", "Hapus objek Deployment lama (<code>kubectl delete deploy grafana</code>) terlebih dahulu agar sub-field <code>rollingUpdate</code> bersih sebelum menjalankan <code>kubectl apply -f k3s/04-grafana.yaml</code>."],
            ["<b>Klaster — <code>PVC Pending</code></b>", "Status PVC tertahan di <code>Pending</code> sebelum workload dibuat.", "Normal pada StorageClass <code>local-path</code> (<code>WaitForFirstConsumer</code>); PVC otomatis menjadi <code>Bound</code> saat Pod penggunanya dijadwalkan."],
            ["<b>Host — Port &amp; Memori</b>", "Port <code>3000</code> bentrok pada <code>docker-lab</code> atau VM 2 GB RAM kehabisan memori.", "Gunakan <code>GRAFANA_PORT=3003 docker compose up -d</code> pada <code>docker-lab</code>. Pada VM RAM kecil, matikan daemon Docker (<code>sudo systemctl disable --now docker docker.socket containerd</code>) atau alokasikan minimal 4 GB RAM."]
        ],
        col_widths=["20%", "31%", "49%"],
        caption="Tabel 6. Penanganan Error Lengkap (Kode Sumber &amp; Operasional Klaster)"
    ))

    sections.append('<h4 class="part">Bagian G — Kamus Fungsi Seluruh Perintah &amp; Flag CLI</h4>')
    sections.append(table(
        ["Perintah / Flag", "Penjelasan Fungsi Teknis Secara Spesifik"],
        [
            ["<code>nproc</code> / <code>free -h</code> / <code>df -h /</code>", "Mengecek jumlah inti CPU, kapasitas RAM/swap dalam satuan terbaca manusia (<code>-h</code>), dan sisa kapasitas disk root."],
            ["<code>python3 -m venv esp32_simulator/.venv</code>", "Membuat lingkungan Python terisolasi bagi simulator agar dependensi <code>paho-mqtt==2.2.0</code> tidak bentrok dengan paket OS."],
            ["<code>curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC=\"--write-kubeconfig-mode 644\" sh -</code>", "<code>-s</code> senyap, <code>-f</code> gagal cepat pada error HTTP, <code>-L</code> ikuti redirect; memasang K3s dengan izin baca file kubeconfig agar dapat disalin ke <code>~/.kube/config</code>."],
            ["<code>./scripts/build_and_import.sh [tag]</code>", "Build image dari <code>./processor</code>, simpan sementara ke <code>/tmp</code>, impor ke runtime <code>containerd</code> K3s (<code>k3s ctr images import</code>), dan cek lewat <code>k3s crictl images</code>."],
            ["<code>kubectl apply -f k3s/</code>", "Menerapkan seluruh manifest YAML <code>00</code>–<code>05</code> secara deklaratif ke API Server K3s."],
            ["<code>kubectl rollout status deploy/... sts/...</code>", "Menunggu hingga proses update/pemulihan seluruh replika selesai dan lulus <code>readinessProbe</code>."],
            ["<code>kubectl get deploy,sts,pods,svc,pvc,hpa,ingress</code>", "Meringkas status seluruh sumber daya klaster aktif (replika, IP internal/NodePort, status PVC <code>Bound</code>, target HPA, dan Ingress)."],
            ["<code>kubectl get pods -l app=iot-processor -w</code>", "Memantau perubahan status Pod pekerja secara berkesinambungan (<code>-w</code> = watch) sesuai selector label <code>app=iot-processor</code>."],
            ["<code>kubectl delete pod &lt;nama&gt;</code> / <code>kubectl describe pod</code>", "Menghapus Pod untuk uji pemulihan/PVC, dan membaca detail alasan terminasi (<code>OOMKilled / Exit Code 137</code>) serta event scheduler."],
            ["<code>kubectl scale deploy/iot-processor --replicas=3</code>", "Mengubah jumlah replika worker menjadi 3 secara langsung untuk pengujian beban seimbang."],
            ["<code>kubectl set env deploy/iot-processor KEY=VAL</code>", "Menyuntikkan/mengubah environment variable template Pod (memicu <i>rolling update</i> terkendali)."],
            ["<code>kubectl rollout undo deploy/iot-processor</code>", "Mengembalikan Deployment ke revisi konfigurasi sebelumnya secara otomatis tanpa <i>downtime</i>."],
            ["<code>kubectl top nodes</code> / <code>kubectl top pods</code>", "Menampilkan konsumsi CPU (millicores) dan RAM (MiB) aktual dari <code>metrics-server</code>."],
            ["<code>kubectl get hpa iot-processor-hpa -w</code>", "Mengamati metrik utilisasi CPU terhadap target <code>50%</code> serta skala replika aktif <code>2..6</code>."],
            ["<code>kubectl port-forward svc/influxdb 8086:8086</code>", "Membuka terowongan sementara ke Service <code>ClusterIP</code> InfluxDB tanpa mengubah tipe service menjadi publik."],
            ["<code>./esp32_simulator/.venv/bin/python -u esp32_simulator/main.py</code>", "Menjalankan simulator unbuffered (<code>-u</code>); mendukung <code>--port</code>, <code>--temp</code>, <code>--interval</code>, <code>--mode flood</code>, <code>--sensor</code>, <code>--count</code>."],
            ["<code>python3 scripts/export_csv.py --start 0 --output ...</code>", "Mengueri InfluxDB API v2 Flux dan mengonversi output CSV beranotasi menjadi berkas CSV 9 kolom standar."],
            ["<code>sudo ufw allow 80/tcp</code> &amp; <code>31883/tcp</code>", "Membuka port masuk firewall hanya untuk UI Grafana (:80) dan MQTT NodePort (:31883)."]
        ],
        col_widths=["34%", "66%"],
        caption="Tabel 7. Kamus Fungsi Seluruh Perintah CLI yang Digunakan"
    ))

    # --- 5. TUGAS, WORKSHEET, RUBRIK, & PRESENTASI ---
    sections.append("<h2>5. LEMBAR KERJA PRAKTIKAN, EVALUASI, RUBRIK, &amp; PANDUAN PRESENTASI</h2>")
    sections.append("<h3>5.1 Lembar Kerja Pengamatan Praktikan &amp; Pertanyaan Evaluasi</h3>")
    sections.append(table(
        ["Sesi / Skenario", "Perintah / Aksi Kunci", "Hasil Pengamatan Terukur (Diisi Praktikan)", "Lampiran"],
        [
            ["Sesi 2 — Docker Lab", "<code>docker rm -f docker-lab-processor-1</code>", "Status worker pasca-hapus: <code>_______</code> | Pulih otomatis? <code>(Ya/Tidak)</code>", "Screenshot <code>ps -a</code>"],
            ["Sesi 3 — Uji 1 End-to-End", "<code>main.py --temp 31.5 --count 2</code>", "Baris tersimpan: <code>____</code> | Panel Grafana <code>200</code>: <code>(__/6)</code>", "Screenshot Grafana"],
            ["Sesi 4 — Uji 2 Self-Healing", "<code>kubectl delete pod &lt;pod&gt;</code>", "Pod lama/baru: <code>_______ / _______</code> | Waktu pulih: <code>____ detik</code>", "Screenshot <code>pods -w</code>"],
            ["Sesi 4 — Uji 3 Shared Sub", "<code>scale --replicas=3</code> + <code>--count 10</code>", "Baris InfluxDB: <code>____/30</code> | Sebaran 3 Pod: <code>___ / ___ / ___</code>", "Screenshot Panel 5"],
            ["Sesi 4 — Uji 4 OOMKilled", "<code>SIMULATE_ALLOC_MB=150</code>", "Reason: <code>_______</code> | Exit Code: <code>___</code> | Restarts DB/Grafana: <code>___</code>", "Screenshot <code>describe</code>"],
            ["Sesi 4 — Uji 5 Rolling Update", "<code>TEMP_THRESHOLD=32.0 APP_VERSION=v2</code>", "Rentang <code>seq</code>: <code>___..___</code> | Celah/duplikasi: <code>(Ada/Tidak)</code>", "Screenshot Panel 6"],
            ["Sesi 5 — Uji 6 PVC Persistence", "<code>delete pod influxdb-0 &lt;grafana&gt;</code>", "Waktu pulih: <code>____ detik</code> | Baris DB sebelum vs sesudah: <code>____ vs ____</code>", "Screenshot <code>get pvc</code>"],
            ["Sesi 5 — Uji 7 HPA Flood + CSV", "<code>CPU_BURN_ITER=15000</code> + <code>--mode flood</code>", "CPU puncak: <code>____%/50%</code> | Replika puncak/akhir: <code>__ / __</code> | Baris CSV: <code>____</code>", "Screenshot <code>get hpa</code>"]
        ],
        col_widths=["21%", "27%", "36%", "16%"],
        caption="Tabel 8. Lembar Kerja Pengamatan Mahasiswa"
    ))

    sections.append("""
<p><b>Pertanyaan Evaluasi Konseptual (Wajib Dijawab dalam Laporan Analisis):</b></p>
<ol>
  <li><b>Kardinalitas InfluxDB:</b> Mengapa <code>sensor_id</code>, <code>zone</code>, dan <code>processed_by</code> dijadikan <i>tag</i> sedangkan <code>seq</code> dijadikan <i>field</i>? Jelaskan konsekuensi memori jika <code>seq</code> disimpan sebagai <i>tag</i>.</li>
  <li><b>Strategi <code>Recreate</code> pada PVC RWO:</b> Mengapa <code>k3s/04-grafana.yaml</code> wajib memakai <code>Recreate</code> alih-alih <code>RollingUpdate</code> ketika terpasang pada <code>grafana-pvc</code> (<code>ReadWriteOnce</code>)?</li>
  <li><b>Isolasi Layanan Internal:</b> Mengapa <code>influxdb</code> hanya diekspos sebagai <code>ClusterIP :8086</code> (diakses via <code>port-forward</code>) sementara <code>mosquitto</code> memakai <code>NodePort 31883</code> dan <code>grafana</code> memakai <code>Ingress :80</code>?</li>
  <li><b>Interaksi Startup &amp; Rollout:</b> Jelaskan bagaimana <code>wait_for_influxdb()</code>, penanda <code>/tmp/mqtt_ready</code> pada <code>readinessProbe</code>, dan <code>maxUnavailable: 0</code> bekerja bersama mencegah kehilangan pesan.</li>
  <li><b>Protokol MQTT v5.0:</b> Mengapa sintaks <code>$share/processor-group/datacenter/#</code> pada Mosquitto 2.0 mensyaratkan <code>protocol=mqtt.MQTTv5</code> dan <code>clean_start=True</code>?</li>
  <li><b>Komparasi Orkestrator:</b> Jelaskan perbedaan mekanisme saat terjadi kegagalan pada <code>docker rm -f</code> (Sesi 2) dibandingkan <code>kubectl delete pod</code> (Sesi 4).</li>
</ol>
""")

    sections.append("<h3>5.2 Rubrik Penilaian (100%) &amp; Ringkasan Demo Presentasi Dosen (8–10 Menit)</h3>")
    sections.append(table(
        ["Kriteria Penilaian", "Bobot", "Indikator Skor Maksimal (85–100% dari Bobot)"],
        [
            ["1. Setup Host, Build Image, &amp; Docker Lab", "<b>15%</b>", "<code>.venv</code>, <code>build_and_import.sh</code>, dan <code>docker-lab/</code> berjalan bersih; bukti gagal permanen <code>docker rm -f</code> lengkap; resource Docker dibersihkan."],
            ["2. Pipeline End-to-End, Grafana, &amp; Ekspor CSV", "<b>20%</b>", "Seluruh 6 panel Grafana aktif (<code>status=200</code>, <code>now-5m</code>, Panel 6 bersih), klasifikasi <code>NORMAL/ALERT</code> tepat, dan <code>export_csv.py</code> valid."],
            ["3. Uji Control Plane (Skenario 2, 3, 4, &amp; 5)", "<b>35%</b>", "<i>Self-Healing</i>, <i>Shared Sub</i> nol duplikasi, <code>OOMKilled 137</code> terisolasi, serta <i>Rolling Update/Rollback</i> tanpa celah <code>seq</code> terverifikasi kuantitatif."],
            ["4. Persistensi Stateful (PVC) &amp; Autoscaling (HPA)", "<b>20%</b>", "<code>influxdb-0</code> &amp; <code>grafana</code> pulih 0 data hilang (<code>Skenario 6</code>) dan <code>HPA</code> terbukti scale-up ke 6 Pod lalu kembali ke 2 (<code>Skenario 7</code>)."],
            ["5. Laporan, Worksheet, &amp; Presentasi Dosen", "<b>10%</b>", "Tabel pengamatan lengkap, 6 jawaban konseptual mendalam, serta demo 8–10 menit &amp; Q&amp;A sesuai <code>docs/PRESENTASI_DOSEN.md</code>."]
        ],
        col_widths=["28%", "8%", "64%"],
        caption="Tabel 9. Rubrik Penilaian Praktikum"
    ))

    sections.append("""
<div class="callout">
  <span class="callout-title">Panduan Singkat Demo Presentasi 8–10 Menit &amp; Poin Q&amp;A Dosen (<code>docs/PRESENTASI_DOSEN.md</code>):</span>
  <b>Alur Demo:</b> (0–1,5m) Arsitektur &amp; kontras <code>docker-lab/</code> vs K3s; (1,5–3m) Live simulator &rarr; Grafana <code>http://localhost</code> (3 zona DHT22, <code>ALERT &gt;27°C</code>, Panel 5–6); (3–4,5m) <code>kubectl delete pod</code> (<i>Self-Healing</i> <code>~3,3s</code>) &amp; pembagian <code>10/10/10</code>; (4,5–6m) <i>Rolling Update</i> <code>v1 &rarr; v2 &rarr; v1</code> (42/42 pesan <code>gapless</code>); (6–7,15m) Bukti isolasi <code>OOMKilled 137</code>; (7,15–8,30m) <i>HPA Flood</i> (<code>2 &rarr; 6</code> Pod di <code>400%/50%</code>); (8,30–10m) Ketahanan PVC (<code>117.003</code> baris utuh) &amp; ekspor CSV.<br>
  <b>Ringkasan Q&amp;A Kunci:</b> (1) <i>SPOF di single-node:</i> terlindungi di level Pod lewat ReplicaSet/PVC/QoS 1, sementara HA node butuh multi-node K3s + klaster broker; (2) <i>Trade-off Grafana vs Flask:</i> observabilitas Flux &amp; provisioning industri vs RAM minimal 4 GB; (3) <i>Recreate vs RollingUpdate:</i> proteksi lock SQLite <code>grafana.db</code> pada RWO PVC vs worker stateless.
</div>
""")

    # --- 6. REFERENCES ---
    sections.append("<h2>6. REFERENSI</h2>")
    sections.append("""
<ol>
  <li>Čilić, I., Krivić, P., Podnar Žarko, I., &amp; Kušek, M. (2023). <i>Performance Evaluation of Container Orchestration Tools in Edge Computing Environments</i>. MDPI Sensors, 23(8), 4008. DOI: <code>10.3390/s23084008</code>.</li>
  <li>Yakubov, D., &amp; Hästbacka, D. (2025). <i>Comparative Analysis of Lightweight Kubernetes Distributions for Edge Computing: Performance and Resource Efficiency</i>. Springer LNCS vol. 15547 / arXiv:2504.03656.</li>
  <li>Skoularikis, M., et al. (2025). <i>Kubernetes in Edge and Cloud Computing: A Comparative Study of K3s, K0s, MicroK8s, and K8s</i>. EEITE 2025. DOI: <code>10.13140/RG.2.2.19852.22403</code>.</li>
  <li>SUSE / Rancher Labs. <i>K3s Lightweight Kubernetes — Architecture, Installation, &amp; Local Path Provisioner</i>. <code>https://docs.k3s.io/</code></li>
  <li>Kubernetes Official Documentation. <i>Deployments, StatefulSets, Container Probes, PersistentVolumes, &amp; HorizontalPodAutoscaler (<code>autoscaling/v2</code>)</i>. <code>https://kubernetes.io/docs/</code></li>
  <li>OASIS Standard (2019). <i>MQTT Version 5.0 — Section 4.8.2 Shared Subscriptions</i>. <code>https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html</code></li>
  <li>InfluxData Documentation. <i>InfluxDB 2.7, Flux Query Language, &amp; Schema Design (Series Cardinality)</i>. <code>https://docs.influxdata.com/influxdb/v2/</code></li>
  <li>Grafana Documentation. <i>Provisioning Datasources &amp; Dashboards</i>. <code>https://grafana.com/docs/grafana/latest/administration/provisioning/</code></li>
  <li>Eclipse Paho MQTT Python Client (<code>paho-mqtt</code> 2.x). <code>https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html</code></li>
</ol>
""")

    # --- 7. APPENDIX: FULL CODE / SCRIPTS / CONFIG ---
    sections.append("<h2>7. LAMPIRAN REFERENSI KODE, SKRIP UTILITAS, &amp; SAMPEL CSV</h2>")
    sections.append('<p class="file-label">7.1 esp32_simulator/main.py (Simulator 3 Sensor DHT22):</p>')
    sections.append(code_block(sim_py, "python", "long-code"))
    sections.append('<p class="file-label">7.2 scripts/build_and_import.sh &amp; docker-lab/docker-compose.yml:</p>')
    sections.append(code_block(build_sh, "bash"))
    sections.append(code_block(dc_yaml, "yaml", "long-code"))
    sections.append('<p class="file-label">7.3 scripts/export_csv.py &amp; k3s/02-influxdb.yaml:</p>')
    sections.append(code_block(export_py, "python", "long-code"))
    sections.append(code_block(inf_yaml, "yaml", "long-code"))

    sections.append('<p class="file-label">7.4 Sampel Keluaran CSV 9 Kolom (examples/sample_sensor_data.csv) &amp; Ringkasan Akses:</p>')
    sections.append(code_block("""
timestamp,sensor_id,zone,temperature,humidity,processed_by,app_version,status,seq
2026-12-08T09:32:17.749966502Z,dht22-01,core-network,22.1,46.3,iot-processor-f9cf86589-55mlc,v1,NORMAL,16
2026-12-08T09:32:17.750995396Z,dht22-02,storage-area,25.5,42.5,iot-processor-f9cf86589-mkrdw,v1,NORMAL,17
2026-12-08T09:32:17.754065973Z,dht22-03,power-ups,28,43.7,iot-processor-f9cf86589-55mlc,v1,ALERT,18
2026-12-08T09:32:27.7575892Z,dht22-01,core-network,28,47.5,iot-processor-f9cf86589-mkrdw,v1,ALERT,31
2026-12-08T09:32:27.758702651Z,dht22-02,storage-area,24.8,47.2,iot-processor-f9cf86589-55mlc,v1,NORMAL,32
2026-12-08T09:32:27.76244007Z,dht22-03,power-ups,28.2,44.1,iot-processor-f9cf86589-mkrdw,v1,ALERT,33
""", "text"))

    sections.append(table(
        ["Layanan", "Endpoint Akses (K3s)", "Endpoint Akses (Docker Lab)", "Kredensial Default &amp; Catatan"],
        [
            ["<b>Grafana UI</b>", "<code>http://localhost</code> (Traefik <code>:80</code>)", "<code>http://localhost:3000</code>", "User: <code>admin</code> | Pass: <code>admin123</code>"],
            ["<b>InfluxDB 2.7</b>", "<code>http://localhost:8086</code> (<i>via port-forward</i>)", "<code>http://localhost:8086</code>", "User: <code>admin</code> | Pass: <code>admin12345</code> | Org: <code>iot-org</code> | Bucket: <code>data-sensor</code> | Token: <code>token-rahasia-kamu</code>"],
            ["<b>Mosquitto MQTT</b>", "<code>127.0.0.1:31883</code> (<code>NodePort</code>)", "<code>127.0.0.1:1883</code>", "<code>allow_anonymous true</code>, <code>persistence false</code> (lingkungan lab lokal)"]
        ],
        col_widths=["16%", "25%", "22%", "37%"],
        caption="Tabel 10. Ringkasan Endpoint dan Kredensial Default Layanan"
    ))

    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Modul Praktikum: Edge Orchestration dengan K3s untuk Smart Datacenter DHT22 Monitoring</title>
<style>{CSS}</style>
</head>
<body>
{"".join(sections)}
</body>
</html>
"""


def main() -> int:
    """Render HTML and compile MODUL_PRAKTIKUM_K3S_IOT.pdf via Google Chrome."""
    output_pdf = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    tmp_html = os.path.join("/tmp", "modul_praktikum_k3s_iot.html")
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

    print(f"[OK] PDF berhasil dibuat: {output_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
