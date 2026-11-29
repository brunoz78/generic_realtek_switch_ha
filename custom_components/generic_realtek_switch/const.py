"""Constants for the Generic Realtek Switch integration."""

DOMAIN = "generic_realtek_switch"
# Domain of this integration before it was renamed; its entries are taken over
OLD_DOMAIN = "horaco_switch"

DEFAULT_PORT = 80
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin"
DEFAULT_SCAN_INTERVAL = 30  # seconds

CONF_SCAN_INTERVAL = "scan_interval"

# CGI endpoints — same as byte4geek/switch-dashboard
CGI_LOGIN     = "/login.cgi"
CGI_INFO      = "/info.cgi"
CGI_PORT_STATS = "/port.cgi?page=stats"
CGI_PORT_CFG  = "/port.cgi"
CGI_REBOOT    = "/reboot.cgi"

# RTLPlayground firmware (JSON interface)
CONF_FIRMWARE = "firmware"
# Entry ID of the switch under the former integration name, set while it is taken over
CONF_MIGRATED_FROM = "migrated_from"
FIRMWARE_CGI = "cgi"
FIRMWARE_RTLPLAYGROUND = "rtlplayground"
RTL_LOGIN_PAGE = "/login.html"
RTL_LOGIN  = "/login"
RTL_INFO   = "/information.json"
RTL_STATUS = "/status.json"
# Since the API reshape of the firmware (logicog/RTLPlayground#768) /status.json
# is split into the port settings and the link state with the counters
RTL_PORTS  = "/ports.json"
RTL_TRAFFIC = "/traffic.json"
RTL_RESET  = "/reset"
RTL_UPLOAD = "/upload"
RTL_CMD    = "/cmd"

# Firmware updates from the GitHub releases of a RTLPlayground fork
CONF_FIRMWARE_REPO = "firmware_repo"
DEFAULT_FIRMWARE_REPO = "brunoz78/RTLPlayground"
RELEASE_CHECK_INTERVAL = 3600  # seconds
# The firmware refuses an upload over the network on a smaller flash: the new
# image goes to the upper half, from 512 KiB on
MIN_FLASH_FOR_UPDATE = 0x100000  # bytes

def object_id(ip: str, suffix: str) -> str:
    """Language-independent object id, e.g. switch_10_0_1_4_port_1_duplex.

    Set explicitly so that IDs don't follow the (translated) entity name.
    """
    return f"switch_{ip.replace('.', '_')}_{suffix}"


# Port entity key → object id suffix ("" = plain "port_N")
PORT_ID_SUFFIX = {"state": "", "tx_bytes": "tx", "rx_bytes": "rx"}


# Port status values
PORT_STATUS_UP       = "up"
PORT_STATUS_DOWN     = "down"
PORT_STATUS_DISABLED = "disable"
