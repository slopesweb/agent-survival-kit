"""Check the offline report in Chrome without a driver or remote page."""
import html
import shutil
import subprocess
import tempfile
from pathlib import Path

chrome = shutil.which("google-chrome") or shutil.which("chromium")
if not chrome:
    raise SystemExit("Install Chrome to run the browser smoke test")

page = (Path(__file__).resolve().parents[1] / "docs/recovery.html").read_text()
probe = """
window.addEventListener('load', () => {
  const select = document.querySelector('select');
  const button = document.querySelector('button');
  const active = () => document.querySelector('article:not([hidden]) h1').textContent;
  if (active() !== 'DRIFT') return;
  button.click();
  if (document.querySelector('article:not([hidden]) .same').offsetHeight) return;
  button.click();
  select.selectedIndex = 0;
  select.dispatchEvent(new Event('change'));
  if (active() !== 'MATCH') return;
  select.selectedIndex = 2;
  select.dispatchEvent(new Event('change'));
  if (active() !== 'DRIFT' || document.documentElement.scrollWidth > window.innerWidth) return;
  parent.document.title = 'Verified ' + window.innerWidth;
});
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp) / "report.html"
    content = html.escape(page.replace("</script>", probe + "</script>"), quote=True)
    for width in (360, 768, 1440):
        path.write_text(f'<title>Pending</title><iframe width="{width}" height="1200" srcdoc="{content}"></iframe>')
        out = subprocess.check_output([chrome, "--headless", "--force-device-scale-factor=1", "--disable-gpu", "--no-sandbox",
              "--disable-background-networking", "--user-data-dir=" + temp + "/profile",
              "--window-size=1600,1400", "--dump-dom", path.as_uri()], text=True, timeout=35)
        if f"<title>Verified {width}</title>" not in out:
            raise SystemExit(f"Dashboard check failed at {width}")
        print(f"Dashboard verified at {width}px")

# Exercise the public download section and decode the real images locally.
site = Path(__file__).resolve().parents[1] / "docs"
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp) / "homepage.html"
    script = """
    window.addEventListener('load', async () => {
      const shots = [...document.querySelectorAll('.shots img')];
      for (const image of shots) {
        image.loading = 'eager';
        if (!image.complete) await new Promise(resolve => image.onload = resolve);
      }
      document.querySelectorAll('button')[1].click();
      if (shots.length === 2 && shots.every(img => img.naturalWidth > 800)
          && document.querySelectorAll('.portable a').length === 3
          && document.querySelector('output').textContent.includes('DRIFT')
          && document.documentElement.scrollWidth <= innerWidth)
        document.title = 'Passed';
    });
    """
    source = (site / "index.html").read_text().replace('loading="lazy"', 'loading="eager"').replace("<head>", f'<head><base href="{site.as_uri()}/">')
    path.write_text(source.replace("</body>", "<script>" + script + "</script></body>"))
    for width in (360, 768, 1440):
        out = subprocess.check_output([chrome, "--headless", "--no-sandbox", "--disable-gpu",
              "--disable-background-networking", "--virtual-time-budget=4500", "--hide-scrollbars",
              "--user-data-dir=" + temp + "/profile", f"--window-size={width},1100",
              "--dump-dom", path.as_uri()], text=True, timeout=40)
        if "<title>Passed</title>" not in out:
            raise SystemExit(f"Homepage check failed at {width}")
