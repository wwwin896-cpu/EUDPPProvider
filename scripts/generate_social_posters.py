import os
import subprocess
import tempfile
from PIL import Image

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

OUTPUT_DIR = r"C:\Users\andmi\AccioWork\2026-11-14-22-15-19-026-81824a97\public\social\2026-12-09"
os.makedirs(OUTPUT_DIR, exist_ok=True)

LOGO_SVG = """
<svg viewBox="0 0 960 300" width="220" height="68" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="cyanGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00D2FF" />
      <stop offset="100%" stop-color="#0E9BC4" />
    </linearGradient>
    <linearGradient id="greenGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#27A56F" />
      <stop offset="100%" stop-color="#10B981" />
    </linearGradient>
  </defs>
  <!-- Circular Battery Loop Icon -->
  <g transform="translate(40, 30)">
    <circle cx="110" cy="110" r="95" stroke="url(#cyanGrad)" stroke-width="18" fill="none" stroke-linecap="round" stroke-dasharray="420 180" />
    <circle cx="110" cy="110" r="65" stroke="url(#greenGrad)" stroke-width="14" fill="none" stroke-linecap="round" stroke-dasharray="280 120" />
    <rect x="94" y="60" width="32" height="100" rx="8" fill="#FFFFFF" />
    <rect x="104" y="44" width="12" height="16" rx="3" fill="#00D2FF" />
    <!-- Dynamic Charge Pulse -->
    <path d="M112 85 L102 110 L114 110 L108 135 L122 105 L110 105 Z" fill="#0E9BC4" />
  </g>
  <!-- Brand Typography -->
  <text x="280" y="145" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, sans-serif" font-weight="900" font-size="78" fill="#FFFFFF" letter-spacing="2">EU DPP PROVIDER</text>
  <text x="282" y="215" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, sans-serif" font-weight="700" font-size="25" fill="#00D2FF" letter-spacing="7.5">DIGITAL PRODUCT PASSPORT SYSTEM</text>
</svg>
"""

COMMON_STYLE = """
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif;
    background: radial-gradient(circle at 85% 15%, #0F355C 0%, #061A2B 55%, #030D17 100%);
    color: #F8FAFC;
    overflow: hidden;
    position: relative;
    -webkit-font-smoothing: antialiased;
  }
  .bg-grid {
    position: absolute;
    inset: 0;
    background-image: 
      linear-gradient(to right, rgba(14, 155, 196, 0.08) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(14, 155, 196, 0.08) 1px, transparent 1px);
    background-size: 40px 40px;
    mask-image: radial-gradient(circle at center, black 40%, transparent 85%);
  }
  .glow-cyan {
    position: absolute;
    width: 500px;
    height: 500px;
    background: radial-gradient(circle, rgba(14, 155, 196, 0.22) 0%, rgba(14, 155, 196, 0) 70%);
    top: -100px;
    right: -100px;
    pointer-events: none;
  }
  .glow-green {
    position: absolute;
    width: 450px;
    height: 450px;
    background: radial-gradient(circle, rgba(39, 165, 111, 0.18) 0%, rgba(39, 165, 111, 0) 70%);
    bottom: -100px;
    left: -100px;
    pointer-events: none;
  }
  .badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    background: rgba(14, 155, 196, 0.15);
    border: 1px solid rgba(0, 210, 255, 0.35);
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 700;
    color: #38BDF8;
    text-transform: uppercase;
    letter-spacing: 1px;
  }
  .badge-amber {
    background: rgba(245, 158, 11, 0.15);
    border-color: rgba(245, 158, 11, 0.4);
    color: #FBBF24;
  }
  .badge-green {
    background: rgba(39, 165, 111, 0.18);
    border-color: rgba(39, 165, 111, 0.4);
    color: #34D399;
  }
  .card-glass {
    background: rgba(11, 30, 60, 0.65);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 20px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.15);
  }
  .highlight-cyan {
    color: #00D2FF;
    text-shadow: 0 0 24px rgba(0, 210, 255, 0.45);
  }
  .highlight-green {
    color: #10B981;
    text-shadow: 0 0 24px rgba(16, 185, 129, 0.4);
  }
</style>
"""

# ==============================================================================
# POSTER 1: 2027 Regulatory Deadline & Timeline (Square & Landscape)
# ==============================================================================
def get_poster1_html(width, height):
    is_square = (width == height)
    padding = "48px 56px" if is_square else "36px 52px"
    h1_size = "56px" if is_square else "44px"
    line_height = "1.15"
    
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
{COMMON_STYLE}
<style>
  .poster-container {{
    width: {width}px;
    height: {height}px;
    padding: {padding};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    z-index: 10;
  }}
  .headline {{
    font-size: {h1_size};
    font-weight: 800;
    line-height: {line_height};
    letter-spacing: -1px;
    margin-top: 12px;
  }}
  .date-hero {{
    font-size: {'68px' if is_square else '52px'};
    font-weight: 900;
    background: linear-gradient(135deg, #FFFFFF 30%, #38BDF8 80%, #00D2FF 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -1.5px;
  }}
</style>
</head>
<body>
  <div class="bg-grid"></div>
  <div class="glow-cyan"></div>
  <div class="glow-green"></div>

  <div class="poster-container">
    <!-- Top Header -->
    <div style="display: flex; justify-content: space-between; align-items: center;">
      <div>{LOGO_SVG}</div>
      <div class="badge badge-amber">
        <span style="width: 8px; height: 8px; border-radius: 50%; background: #F59E0B; box-shadow: 0 0 8px #F59E0B;"></span>
        REGULATION (EU) 2023/1542 · ART. 77
      </div>
    </div>

    <!-- Main Content Body -->
    <div style="margin: {'20px 0' if is_square else '12px 0'};">
      <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
        <span class="badge badge-cyan" style="background: rgba(14,155,196,0.2);">MANDATORY COMPLIANCE MILESTONE</span>
        <span style="font-size: 14px; color: #94A3B8; font-weight: 600;">EV · LMT (≤25kg) · Industrial (>2kWh)</span>
      </div>

      <div class="date-hero">18 FEBRUARY 2027</div>
      <div class="headline">
        Is Your Battery Passport <span class="highlight-cyan">Ready for Europe?</span>
      </div>
      
      <!-- Feature Matrix Cards -->
      <div style="display: grid; grid-template-columns: {'repeat(2, 1fr)' if is_square else 'repeat(4, 1fr)'}; gap: 16px; margin-top: {'24px' if is_square else '18px'};">
        
        <div class="card-glass" style="padding: 18px 20px;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            <div style="width: 36px; height: 36px; border-radius: 10px; background: rgba(14,155,196,0.2); display: flex; align-items: center; justify-content: center; color: #00D2FF; font-size: 18px;">📱</div>
            <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">GS1 Digital Link</div>
          </div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">2D Data Matrix laser serialization with &lt;50ms global DNS resolution.</div>
        </div>

        <div class="card-glass" style="padding: 18px 20px;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            <div style="width: 36px; height: 36px; border-radius: 10px; background: rgba(39,165,111,0.2); display: flex; align-items: center; justify-content: center; color: #10B981; font-size: 18px;">🌿</div>
            <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">PCF & LCA Engine</div>
          </div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">ISO 14067 carbon footprint declaration & performance class readiness.</div>
        </div>

        <div class="card-glass" style="padding: 18px 20px;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            <div style="width: 36px; height: 36px; border-radius: 10px; background: rgba(168,85,247,0.2); display: flex; align-items: center; justify-content: center; color: #C084FC; font-size: 18px;">🔒</div>
            <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">eIDAS 2.0 QSeal</div>
          </div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">Qualified digital seal integration with DG GROW Registry filing support.</div>
        </div>

        <div class="card-glass" style="padding: 18px 20px;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            <div style="width: 36px; height: 36px; border-radius: 10px; background: rgba(56,189,248,0.2); display: flex; align-items: center; justify-content: center; color: #38BDF8; font-size: 18px;">🏛️</div>
            <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">10-Year Sovereign Vault</div>
          </div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">EU-sovereign data custody with ZKP formulation shielding & 10-year retention SLA.</div>
        </div>

      </div>
    </div>

    <!-- Bottom Footer Bar -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.1);">
      <div style="display: flex; align-items: center; gap: 16px;">
        <span style="font-weight: 800; font-size: 16px; color: #00D2FF; letter-spacing: 0.5px;">eudppprovider.com</span>
        <span style="color: #64748B;">|</span>
        <span style="font-size: 12px; color: #94A3B8;">SUZHOU GEEKTION TECHNOLOGY CO.,LTD</span>
      </div>
      <div style="background: linear-gradient(135deg, #0E9BC4 0%, #00D2FF 100%); color: #061A2B; font-weight: 800; font-size: 14px; padding: 10px 24px; border-radius: 9999px; box-shadow: 0 4px 20px rgba(0,210,255,0.4);">
        Get Compliance Gap Assessment →
      </div>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# POSTER 2: 71 Statutory Data Requirements Architecture (Square & Landscape)
# ==============================================================================
def get_poster2_html(width, height):
    is_square = (width == height)
    padding = "44px 52px" if is_square else "32px 48px"
    h1_size = "48px" if is_square else "38px"
    
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
{COMMON_STYLE}
<style>
  .poster-container {{
    width: {width}px;
    height: {height}px;
    padding: {padding};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    z-index: 10;
  }}
  .domain-tag {{
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 14px;
    background: rgba(15, 35, 65, 0.7);
    border: 1px solid rgba(14, 155, 196, 0.25);
    border-radius: 12px;
    font-size: 13px;
    font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="bg-grid"></div>
  <div class="glow-cyan"></div>
  <div class="glow-green"></div>

  <div class="poster-container">
    <!-- Top Header -->
    <div style="display: flex; justify-content: space-between; align-items: center;">
      <div>{LOGO_SVG}</div>
      <div class="badge badge-green">
        <span style="width: 8px; height: 8px; border-radius: 50%; background: #10B981; box-shadow: 0 0 8px #10B981;"></span>
        ANNEX XIII · CATEGORY APPLICABILITY
      </div>
    </div>

    <!-- Main Content Body -->
    <div style="margin: {'16px 0' if is_square else '8px 0'};">
      <div style="font-size: {h1_size}; font-weight: 800; line-height: 1.15; letter-spacing: -1px; margin-bottom: 12px;">
        <span class="highlight-cyan">71 Data Points.</span> 7 Compliance Domains.<br>
        One Sovereign Architecture.
      </div>
      <p style="font-size: {'16px' if is_square else '14px'}; color: #94A3B8; max-width: 850px; line-height: 1.45; margin-bottom: 18px;">
        Structure your battery passport pipeline across statutory data dimensions (applicability differs by battery category under Regulation (EU) 2023/1542).
      </p>

      <!-- 7 Domains Matrix -->
      <div style="display: grid; grid-template-columns: {'repeat(2, 1fr)' if is_square else 'repeat(4, 1fr)'}; gap: 12px;">
        
        <div class="domain-tag">
          <span style="font-size: 16px;">🏷️</span>
          <div>
            <div style="color: #FFFFFF; font-weight: 700;">1. Identity & UPI (12)</div>
            <div style="font-size: 11px; color: #94A3B8;">GTIN, SGTIN, battery category, dates</div>
          </div>
        </div>

        <div class="domain-tag">
          <span style="font-size: 16px;">🔬</span>
          <div>
            <div style="color: #FFFFFF; font-weight: 700;">2. Materials & Recycled (11)</div>
            <div style="font-size: 11px; color: #94A3B8;">Co, Li, Ni, Pb %, ZKP protected</div>
          </div>
        </div>

        <div class="domain-tag">
          <span style="font-size: 16px;">🌿</span>
          <div>
            <div style="color: #FFFFFF; font-weight: 700;">3. Carbon Footprint PCF (9)</div>
            <div style="font-size: 11px; color: #94A3B8;">LCA carbon total, class A-E, OECD</div>
          </div>
        </div>

        <div class="domain-tag">
          <span style="font-size: 16px;">⚡</span>
          <div>
            <div style="color: #FFFFFF; font-weight: 700;">4. Performance & Durability (10)</div>
            <div style="font-size: 11px; color: #94A3B8;">Capacity, voltage, cycle life, power</div>
          </div>
        </div>

        <div class="domain-tag">
          <span style="font-size: 16px;">📊</span>
          <div>
            <div style="color: #FFFFFF; font-weight: 700;">5. BMS Telematics (10)</div>
            <div style="font-size: 11px; color: #94A3B8;">SOH %, EFC, internal resistance</div>
          </div>
        </div>

        <div class="domain-tag">
          <span style="font-size: 16px;">🛡️</span>
          <div>
            <div style="color: #FFFFFF; font-weight: 700;">6. Dismantling & Safety (11)</div>
            <div style="font-size: 11px; color: #94A3B8;">Extinguishing agents, manual, MSDS</div>
          </div>
        </div>

        <div class="domain-tag" style="grid-column: {'span 2' if is_square else 'span 2'}; background: rgba(39, 165, 111, 0.15); border-color: rgba(39, 165, 111, 0.4);">
          <span style="font-size: 16px;">🏛️</span>
          <div>
            <div style="color: #34D399; font-weight: 700;">7. CE DoC & eIDAS QSeal (8)</div>
            <div style="font-size: 11px; color: #94A3B8;">Qualified digital seal, DG GROW registry filing receipt</div>
          </div>
        </div>

      </div>
    </div>

    <!-- Bottom Footer Bar -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.1);">
      <div style="display: flex; align-items: center; gap: 16px;">
        <span style="font-weight: 800; font-size: 16px; color: #00D2FF;">eudppprovider.com</span>
        <span style="color: #64748B;">|</span>
        <span style="font-size: 12px; color: #94A3B8;">Download Full 71-Point Excel Checklist (.xlsx)</span>
      </div>
      <div style="background: linear-gradient(135deg, #10B981 0%, #059669 100%); color: #FFFFFF; font-weight: 800; font-size: 14px; padding: 10px 24px; border-radius: 9999px; box-shadow: 0 4px 20px rgba(16,185,129,0.35);">
        Explore Free Portal Simulator →
      </div>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# POSTER 3: 10-Year Sovereign Data Vault & Privacy Protection (Square & Landscape)
# ==============================================================================
def get_poster3_html(width, height):
    is_square = (width == height)
    padding = "44px 52px" if is_square else "32px 48px"
    h1_size = "50px" if is_square else "40px"
    
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
{COMMON_STYLE}
<style>
  .poster-container {{
    width: {width}px;
    height: {height}px;
    padding: {padding};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    z-index: 10;
  }}
  .feature-box {{
    background: rgba(11, 30, 60, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 16px 20px;
    backdrop-filter: blur(12px);
  }}
</style>
</head>
<body>
  <div class="bg-grid"></div>
  <div class="glow-cyan"></div>
  <div class="glow-green"></div>

  <div class="poster-container">
    <!-- Top Header -->
    <div style="display: flex; justify-content: space-between; align-items: center;">
      <div>{LOGO_SVG}</div>
      <div class="badge badge-cyan">
        <span style="width: 8px; height: 8px; border-radius: 50%; background: #00D2FF; box-shadow: 0 0 8px #00D2FF;"></span>
        DATA SOVEREIGNTY & IP PROTECTION
      </div>
    </div>

    <!-- Main Content Body -->
    <div style="margin: {'16px 0' if is_square else '8px 0'};">
      <div style="font-size: {h1_size}; font-weight: 800; line-height: 1.15; letter-spacing: -1px; margin-bottom: 12px;">
        10-Year Sovereign Vault.<br>
        <span class="highlight-cyan">Zero-Knowledge IP Shielding.</span>
      </div>
      <p style="font-size: {'16px' if is_square else '14px'}; color: #94A3B8; max-width: 860px; line-height: 1.45; margin-bottom: 18px;">
        Comply with EU transparency mandates without exposing proprietary cathode formulas, supply chain costs, or intellectual property.
      </p>

      <!-- 4 Pillars Grid -->
      <div style="display: grid; grid-template-columns: {'repeat(2, 1fr)' if is_square else 'repeat(4, 1fr)'}; gap: 14px;">
        
        <div class="feature-box">
          <div style="color: #00D2FF; font-size: 24px; margin-bottom: 6px;">🛡️</div>
          <div style="color: #FFFFFF; font-weight: 700; font-size: 16px; margin-bottom: 4px;">Zero-Knowledge Proofs</div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">Cryptographically verify BOM and recycled thresholds with zero formula leakage.</div>
        </div>

        <div class="feature-box">
          <div style="color: #10B981; font-size: 24px; margin-bottom: 6px;">🏛️</div>
          <div style="color: #FFFFFF; font-weight: 700; font-size: 16px; margin-bottom: 4px;">10-Year Custody SLA</div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">EU-sovereign data custody with 10-year retention and 99.9% platform availability SLA.</div>
        </div>

        <div class="feature-box">
          <div style="color: #F59E0B; font-size: 24px; margin-bottom: 6px;">🔐</div>
          <div style="color: #FFFFFF; font-weight: 700; font-size: 16px; margin-bottom: 4px;">4-Tier Role Access</div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">Granular role separation for Public, Customs, Recyclers, and OEM Administrators.</div>
        </div>

        <div class="feature-box">
          <div style="color: #C084FC; font-size: 24px; margin-bottom: 6px;">⚡</div>
          <div style="color: #FFFFFF; font-weight: 700; font-size: 16px; margin-bottom: 4px;">Dual Deployment</div>
          <div style="font-size: 13px; color: #94A3B8; line-height: 1.4;">Choose between Sovereign Cloud Hosting (SaaS) or Private Enterprise Deployment.</div>
        </div>

      </div>
    </div>

    <!-- Bottom Footer Bar -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.1);">
      <div style="display: flex; align-items: center; gap: 16px;">
        <span style="font-weight: 800; font-size: 16px; color: #00D2FF;">eudppprovider.com</span>
        <span style="color: #64748B;">|</span>
        <span style="font-size: 12px; color: #94A3B8;">Inquiries: info@eudppprovider.com</span>
      </div>
      <div style="background: linear-gradient(135deg, #0E9BC4 0%, #00D2FF 100%); color: #061A2B; font-weight: 800; font-size: 14px; padding: 10px 24px; border-radius: 9999px; box-shadow: 0 4px 20px rgba(0,210,255,0.35);">
        Request Technical Architecture Brief →
      </div>
    </div>
  </div>
</body>
</html>
"""

def generate_all():
    tasks = [
        ("poster1_deadline_1080x1080.png", get_poster1_html(1080, 1080), 1080, 1080),
        ("poster1_deadline_1200x627.png", get_poster1_html(1200, 627), 1200, 627),
        ("poster2_71data_1080x1080.png", get_poster2_html(1080, 1080), 1080, 1080),
        ("poster2_71data_1200x627.png", get_poster2_html(1200, 627), 1200, 627),
        ("poster3_vault_1080x1080.png", get_poster3_html(1080, 1080), 1080, 1080),
        ("poster3_vault_1200x627.png", get_poster3_html(1200, 627), 1200, 627),
    ]

    for filename, html, w, h in tasks:
        output_path = os.path.join(OUTPUT_DIR, filename)
        with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as f:
            f.write(html)
            temp_html = f.name
        try:
            cmd = [
                CHROME_PATH,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-device-scale-factor=2",
                f"--window-size={w},{h}",
                f"--screenshot={output_path}",
                f"file:///{temp_html.replace(os.sep, '/')}"
            ]
            subprocess.run(cmd, check=True)
            img = Image.open(output_path)
            if img.size != (w, h):
                img = img.resize((w, h), Image.Resampling.LANCZOS)
                img.save(output_path, "PNG", optimize=True)
            print(f"Generated: {output_path} ({w}x{h})")
        finally:
            if os.path.exists(temp_html):
                os.remove(temp_html)

if __name__ == "__main__":
    generate_all()
