from __future__ import annotations
import argparse,time,threading,webbrowser
from nombra.service import NomBraService
from dashboard.server import DashboardServer
from version import APP_NAME,VERSION,CODENAME
def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int);p.add_argument("--no-browser",action="store_true");p.add_argument("--demo",action="store_true");a=p.parse_args()
    service=NomBraService(demo=a.demo);server=DashboardServer(service,a.port or service.config["dashboard_port"]);server.start()
    url=f"http://127.0.0.1:{server.httpd.server_port}/#token={server.token}"
    print(f"{APP_NAME} {VERSION} — {CODENAME}\nDashboard: {url}\nLoopback only. Ctrl+C to exit.")
    if not a.no_browser:webbrowser.open(url)
    stop=threading.Event()
    def scheduler():
        while not stop.wait(int(service.config["monitor_interval_seconds"])):service.refresh_all()
    threading.Thread(target=scheduler,daemon=True).start()
    try:
        while True:time.sleep(1)
    except KeyboardInterrupt:pass
    finally:stop.set();server.close();service.close()
if __name__=="__main__":main()
