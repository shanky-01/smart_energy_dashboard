# components/ui.py — Reusable HTML/CSS component builders

def metric_card(icon: str, label: str, value: str, unit: str,
                trend: str, trend_positive: bool, color: str) -> str:
    """Returns HTML for a metric card matching the React MetricCard component."""
    trend_color = "#ff6b6b" if trend_positive else "#00e5a0"
    trend_bg    = "rgba(255,107,107,0.10)" if trend_positive else "rgba(0,229,160,0.10)"
    return f"""
<div style="
    background: rgba(10,22,40,0.75);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(0,180,216,0.09);
    box-shadow: 0 4px 28px rgba(0,0,0,0.45), 0 0 28px {color}10;
    border-radius: 16px;
    padding: 18px;
    min-height: 115px;
    display: flex; flex-direction: column; gap: 12px;
    transition: transform 0.2s ease;
">
  <div style="display:flex; align-items:center; justify-content:space-between;">
    <div style="
        background: {color}18; border: 1px solid {color}28;
        border-radius: 10px; padding: 8px; width:34px; height:34px;
        display:flex; align-items:center; justify-content:center; font-size:16px;
    ">{icon}</div>
    <span style="
        color:{trend_color}; background:{trend_bg};
        font-family:'JetBrains Mono',monospace; font-size:10px;
        padding: 2px 8px; border-radius:999px;
    ">{trend}</span>
  </div>
  <div>
    <div style="display:flex; align-items:baseline; gap:6px;">
      <span style="
          font-size:22px; font-weight:700;
          font-family:'JetBrains Mono',monospace;
          color:{color}; text-shadow: 0 0 14px {color}45;
      ">{value}</span>
      <span style="font-size:11px; color:#4d7fa8;">{unit}</span>
    </div>
    <p style="font-size:11px; color:#4d7fa8; margin:2px 0 0 0;">{label}</p>
  </div>
</div>"""


def device_card(device: dict) -> str:
    """Returns HTML for a device card matching React DeviceCard."""
    from utils.data import HEALTH_COLORS
    health_color = HEALTH_COLORS.get(device["healthStatus"], "#4d7fa8")
    icon_bg  = "rgba(0,180,216,0.12)" if device["status"] else "rgba(255,255,255,0.04)"
    icon_bdr = "rgba(0,180,216,0.22)" if device["status"] else "rgba(255,255,255,0.06)"
    icon_col = "#00b4d8" if device["status"] else "#4d7fa8"
    status_label = "ON" if device["status"] else "OFF"
    status_bg    = "rgba(0,180,216,0.08)" if device["status"] else "rgba(255,255,255,0.03)"
    status_col   = "#00b4d8" if device["status"] else "#4d7fa8"
    status_bdr   = "rgba(0,180,216,0.18)" if device["status"] else "rgba(255,255,255,0.06)"
    power_str    = f"{device['power']} kW" if device["status"] else "Standby"
    toggle_bg    = "rgba(0,180,216,0.8)" if device["status"] else "rgba(20,40,65,0.9)"
    toggle_pos   = "calc(100% - 18px)" if device["status"] else "2px"

    return f"""
<div style="
    background: rgba(10,22,40,0.75);
    border: 1px solid rgba(0,180,216,0.09);
    border-radius: 12px; padding: 14px;
    transition: transform 0.2s ease;
">
  <div style="display:flex; align-items:flex-start; justify-content:space-between; gap:8px; margin-bottom:10px;">
    <div style="display:flex; align-items:center; gap:8px; min-width:0;">
      <div style="
          background:{icon_bg}; border:1px solid {icon_bdr};
          border-radius:8px; padding:6px; flex-shrink:0; font-size:14px;
      ">{device['icon']}</div>
      <div>
        <p style="color:#c8def5; font-size:12px; font-weight:600; margin:0;">{device['name']}</p>
        <p style="color:#4d7fa8; font-size:10px; font-family:'JetBrains Mono',monospace; margin:0;">{power_str}</p>
      </div>
    </div>
    <div style="
        background:{toggle_bg}; width:36px; height:20px;
        border-radius:999px; position:relative; flex-shrink:0;
        box-shadow: {'0 0 10px rgba(0,180,216,0.35)' if device['status'] else 'none'};
    ">
      <div style="
          position:absolute; top:2px; left:{toggle_pos};
          width:16px; height:16px; border-radius:50%;
          background:white; transition:all 0.3s ease;
      "></div>
    </div>
  </div>
  <div style="display:flex; align-items:center; justify-content:space-between;">
    <div style="display:flex; align-items:center; gap:6px;">
      <div style="width:6px; height:6px; border-radius:50%; background:{health_color};"></div>
      <span style="color:{health_color}; font-size:10px; font-family:'JetBrains Mono',monospace;">{device['health']}</span>
    </div>
    <span style="
        background:{status_bg}; color:{status_col};
        border:1px solid {status_bdr}; border-radius:999px;
        font-size:10px; font-family:'JetBrains Mono',monospace;
        padding: 2px 8px;
    ">{status_label}</span>
  </div>
</div>"""


def anomaly_card(alert: dict) -> str:
    """Returns HTML for an anomaly alert card."""
    cfg = {
        "critical": {"color": "#ff3d3d", "bg": "rgba(255,61,61,0.07)",   "border": "rgba(255,61,61,0.2)"},
        "warning":  {"color": "#ffd60a", "bg": "rgba(255,214,10,0.07)",  "border": "rgba(255,214,10,0.2)"},
        "info":     {"color": "#00b4d8", "bg": "rgba(0,180,216,0.07)",   "border": "rgba(0,180,216,0.2)"},
    }[alert["severity"]]
    return f"""
<div style="
    background:{cfg['bg']}; border:1px solid {cfg['border']};
    border-radius:12px; padding:14px; display:flex; gap:12px; margin-bottom:8px;
">
  <span style="color:{cfg['color']}; font-size:14px; flex-shrink:0; margin-top:2px;">⚠</span>
  <div style="flex:1; min-width:0;">
    <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:4px;">
      <span style="color:{cfg['color']}; font-size:10px; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; font-family:'JetBrains Mono',monospace;">{alert['device']}</span>
      <span style="color:#4d7fa8; font-size:10px; font-family:'JetBrains Mono',monospace; flex-shrink:0;">{alert['time']}</span>
    </div>
    <p style="color:#c8def5; font-size:11px; margin:0 0 4px 0; line-height:1.4;">{alert['message']}</p>
    <p style="color:#4d7fa8; font-size:10px; margin:0; line-height:1.4;">{alert['detail']}</p>
  </div>
</div>"""


def section_header(title: str, subtitle: str = "", badge: str = "",
                   badge_color: str = "#00b4d8") -> str:
    """Returns HTML for a section header."""
    badge_html = f"""<span style="
        width:6px; height:6px; border-radius:50%;
        background:{badge_color}; display:inline-block; margin-right:4px;
        animation: pulse 2s ease-in-out infinite;
    "></span><span style="font-size:10px; font-family:'JetBrains Mono',monospace; color:{badge_color};">{badge}</span>""" if badge else ""

    return f"""
<div style="display:flex; align-items:flex-start; justify-content:space-between; margin-bottom:14px;">
  <div>
    <h3 style="color:#c8def5; font-size:13px; font-weight:600; font-family:'Inter',sans-serif; margin:0;">{title}</h3>
    {"" if not subtitle else f'<p style="color:#2d5a7a; font-size:11px; margin:3px 0 0 0;">{subtitle}</p>'}
  </div>
  {f'<div style="display:flex;align-items:center;gap:4px;">{badge_html}</div>' if badge else ''}
</div>"""


def glass_panel(content_html: str, extra_style: str = "") -> str:
    """Wraps content in a glass card panel."""
    # Kept on one line: a blank line inside the tag (when extra_style is empty)
    # ends the HTML block in Markdown and shows a stray '">' on the page.
    style = ("background:rgba(10,22,40,0.75);backdrop-filter:blur(14px);"
             "border:1px solid rgba(0,180,216,0.09);"
             "box-shadow:0 4px 28px rgba(0,0,0,0.45),inset 0 1px 0 rgba(255,255,255,0.03);"
             "border-radius:16px;padding:20px;" + " ".join(extra_style.split()))
    return f'<div style="{style}">{content_html}</div>'


def smart_feature_card(feature: dict) -> str:
    """Returns HTML for a smart infrastructure feature card."""
    color = feature["color"]
    return f"""
<div style="
    background:{color}08; border:1px solid {color}1e;
    border-radius:12px; padding:16px; text-align:center;
    transition: transform 0.2s ease;
">
  <div style="font-size:24px; margin-bottom:10px;">{feature['icon']}</div>
  <p style="color:#c8def5; font-size:12px; font-weight:600; margin:0 0 4px 0;">{feature['label']}</p>
  <p style="color:{color}; font-size:10px; font-family:'JetBrains Mono',monospace; margin:0;">{feature['desc']}</p>
</div>"""


def legend_row(items: list[tuple[str, str]]) -> str:
    """Returns inline legend HTML: list of (label, color) pairs."""
    items_html = "".join([
        f'<div style="display:flex;align-items:center;gap:6px;">'
        f'<div style="width:14px;height:2px;border-radius:1px;background:{c};"></div>'
        f'<span style="color:#2d5a7a;font-size:10px;font-family:\'JetBrains Mono\',monospace;">{l}</span>'
        f'</div>'
        for l, c in items
    ])
    return f'<div style="display:flex;flex-wrap:wrap;gap:16px;margin-top:10px;">{items_html}</div>'


def zone_card(zone: dict, color: str) -> str:
    """Farm irrigation zone card."""
    return f"""
<div style="
    background:{color}08; border:1px solid {color}20;
    border-radius:12px; padding:16px; margin-bottom:10px;
">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
    <span style="color:#c8def5;font-size:12px;font-weight:600;">{zone['name']}</span>
    <span style="
        background:{color}15;color:{color};border:1px solid {color}30;
        border-radius:999px;font-size:10px;padding:2px 8px;
        font-family:'JetBrains Mono',monospace;text-transform:capitalize;
    ">{zone['status']}</span>
  </div>
  <div style="margin-bottom:8px;">
    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
      <span style="color:#4d7fa8;font-size:10px;">Soil Moisture</span>
      <span style="color:{color};font-size:10px;font-family:'JetBrains Mono',monospace;">{zone['moisture']}%</span>
    </div>
    <div style="height:6px;border-radius:3px;background:rgba(255,255,255,0.06);">
      <div style="
          height:100%;width:{zone['moisture']}%;border-radius:3px;
          background:{color};box-shadow:0 0 6px {color}50;
      "></div>
    </div>
  </div>
  <div style="display:flex;gap:16px;">
    <span style="color:#4d7fa8;font-size:10px;">Area: <span style="color:#c8def5;">{zone['coverage']}</span></span>
    <span style="color:#4d7fa8;font-size:10px;">Flow: <span style="color:#c8def5;">{zone['flow']}</span></span>
  </div>
</div>"""


def room_card(room: dict) -> str:
    """Home room card."""
    active = room["status"] == "active"
    color = "#00b4d8" if active else "#4d7fa8"
    status_color = "#00e5a0" if active else "#4d7fa8"
    bg_col = "rgba(0,180,216,0.06)" if active else "rgba(255,255,255,0.03)"
    bdr_col = "rgba(0,180,216,0.15)" if active else "rgba(255,255,255,0.06)"
    return f"""
<div style="
    background:{bg_col};border:1px solid {bdr_col};
    border-radius:12px;padding:16px;
">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
    <span style="font-size:16px;">{room['icon']}</span>
    <span style="color:#c8def5;font-size:12px;font-weight:600;">{room['name']}</span>
  </div>
  <div style="display:flex;flex-direction:column;gap:6px;">
    <div style="display:flex;justify-content:space-between;">
      <span style="color:#4d7fa8;font-size:10px;">Usage</span>
      <span style="color:{color};font-size:10px;font-family:'JetBrains Mono',monospace;">{room['usage']}</span>
    </div>
    <div style="display:flex;justify-content:space-between;">
      <span style="color:#4d7fa8;font-size:10px;">Devices</span>
      <span style="color:#c8def5;font-size:10px;font-family:'JetBrains Mono',monospace;">{room['devices']} active</span>
    </div>
    <div style="display:flex;justify-content:space-between;">
      <span style="color:#4d7fa8;font-size:10px;">Temperature</span>
      <span style="color:#ff6b35;font-size:10px;font-family:'JetBrains Mono',monospace;">{room['temp']}</span>
    </div>
  </div>
  <div style="display:flex;align-items:center;gap:6px;margin-top:8px;">
    <div style="width:6px;height:6px;border-radius:50%;background:{status_color};"></div>
    <span style="color:{status_color};font-size:10px;text-transform:capitalize;">{room['status']}</span>
  </div>
</div>"""