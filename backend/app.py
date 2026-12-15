import os

from contextlib import asynccontextmanager
from fastapi import FastAPI, status, HTTPException
from dotenv import load_dotenv
from tplinkrouterc6u import TplinkRouterProvider

load_dotenv()

router = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global router

    router = TplinkRouterProvider.get_client_safe(
        host=os.getenv("ROUTER_IP"),
        password=os.getenv("ROUTER_PASSWORD")
    )

    router.authorize()

    print("Connected to router")

    yield

app = FastAPI(lifespan=lifespan)

@app.get("/router/devices", status_code=status.HTTP_200_OK)
def get_devices():
    try:
        router_status = router.get_status()

        devices = [
            {
                "name": device.hostname,
                "ip": device.ipaddr,
                "mac": device.macaddr,
                "connectionType": device.type.value
            }
            for device in router_status.devices
        ]

        return {
            "devices": devices,
            "clientsTotal": router_status.clients_total,
            "wiredClientsTotal": router_status.wired_total,
            "wifiClientsTotal": router_status.wifi_clients_total
        }
    except:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not fetch router status")

@app.get("/router/status", status_code=status.HTTP_200_OK)
def get_router_status():
    try:
        router_status = router.get_status()

        return {
            "wanIp": router_status.wan_ipv4_addr,
            "lanIp": router_status.lan_ipv4_addr,
            "internetStatus": router_status.internet_status,
            "cpuUsage": router_status.cpu_usage,
            "memoryUsage": router_status.mem_usage,
        }
    except:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not fetch router status")

@app.get("/router/info", status_code=status.HTTP_200_OK)
def get_router_info():
    try:
        firmware = router.get_firmware()
        
        return {
            "model": firmware.model,
            "hardwareVersion": firmware.hardware_version,
            "firmwareVersion": firmware.firmware_version,
        }
    except:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="dwawda")

@app.post("/router/reboot", status_code=status.HTTP_200_OK)
def reboot():
    try:
        router.reboot()
        
        return {
            "status": "OK"
        }
    except:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to reboot router")

