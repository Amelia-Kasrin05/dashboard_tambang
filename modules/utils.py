from pathlib import Path
from datetime import datetime

def check_file_freshness(file_path: str):
    try:
        mtime = Path(file_path).stat().st_mtime
        hours = (datetime.now() - datetime.fromtimestamp(mtime)).total_seconds() / 3600

        if hours < 2:
            return "🟢 Fresh", hours
        elif hours < 6:
            return "🟡 Perlu Update", hours
        else:
            return "🔴 Data Lama", hours
    except:
        return "⚪ Unknown", None

def get_period_label(start, end):
    if start == end:
        return start.strftime("%d %B %Y")
    return f"{start.strftime('%d %B %Y')} – {end.strftime('%d %B %Y')}"
